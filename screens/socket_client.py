import socket
import json
import struct
import threading
import uuid
import time
from typing import Optional, Callable, Dict, Any


class SocketClient:
    def __init__(self):
        self.socket = None
        self.connected = False
        self.pending_requests: Dict[str, dict] = {} # request_id -> response_dict
        self.request_events: Dict[str, threading.Event] = {} # request_id -> Event
        self.lock = threading.Lock()
        self.event_callback: Optional[Callable[[dict], None]] = None
        self.listen_thread = None
    
    def set_event_callback(self, callback: Callable[[dict], None]):
        self.event_callback = callback
    
    def connect(self, host: str = "localhost", port: int = 5555) -> tuple[bool, str]:
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            # Remove timeout as we'll use a thread with select/blocking read
            # self.socket.settimeout(None) 
            self.socket.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
            self.socket.connect((host, port))
            self.connected = True
            
            # Start listening thread
            self.listen_thread = threading.Thread(target=self._listen_loop, daemon=True)
            self.listen_thread.start()
            
            return True, "Connected successfully"
        except Exception as e:
            return False, f"Connection failed: {str(e)}"
    
    def send_request(self, data: dict, timeout: float = 5.0) -> dict:
        if not self.connected or not self.socket:
            return {"success": False, "message": "Not connected to server"}
        
        request_id = str(uuid.uuid4())
        data["request_id"] = request_id
        
        event = threading.Event()
        with self.lock:
            self.request_events[request_id] = event
        
        try:
            message_data = json.dumps(data).encode('utf-8')
            message_length = struct.pack('!I', len(message_data))
            self.socket.sendall(message_length + message_data)
            
            # Wait for response
            if event.wait(timeout):
                with self.lock:
                    response = self.pending_requests.pop(request_id, None)
                    del self.request_events[request_id]
                
                if response:
                    return response
                else:
                    return {"success": False, "message": "Empty response received"}
            else:
                with self.lock:
                    self.pending_requests.pop(request_id, None)
                    self.request_events.pop(request_id, None)
                return {"success": False, "message": "Request timed out"}
                
        except Exception as e:
            with self.lock:
                self.pending_requests.pop(request_id, None)
                self.request_events.pop(request_id, None)
            return {"success": False, "message": f"Request failed: {str(e)}"}
    
    def _listen_loop(self):
        while self.connected:
            try:
                # Read length (4 bytes)
                length_data = self._recv_all(4)
                if not length_data:
                    break
                
                message_length = struct.unpack('!I', length_data)[0]
                
                # Read message body
                message_data = self._recv_all(message_length)
                if not message_data:
                    break
                
                message = json.loads(message_data.decode('utf-8'))
                
                if message.get("type") == "event":
                    if self.event_callback:
                        # Call callback in a separate thread/safe way or just direct if simple
                        # For UI updates, the callback usually needs to use .after(), which is thread-safe
                        self.event_callback(message)
                
                elif "request_id" in message:
                    request_id = message["request_id"]
                    with self.lock:
                        if request_id in self.request_events:
                            self.pending_requests[request_id] = message
                            self.request_events[request_id].set()
            except Exception as e:
                print(f"[CLIENT SOCKET ERROR] {e}")
                break
        
        self.connected = False
        print("[CLIENT] Disconnected from server")
        # Could trigger an on_disconnect callback here
    
    def _recv_all(self, length):
        data = b''
        while len(data) < length:
            try:
                chunk = self.socket.recv(length - len(data))
                if not chunk:
                    return None
                data += chunk
            except:
                return None
        return data

    def disconnect(self):
        self.connected = False
        if self.socket:
            try:
                self.socket.close()
            except:
                pass
        self.socket = None
