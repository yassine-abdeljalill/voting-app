import socket
import threading
import json
import struct
import time
from screens.data_manager import DataManager
from screens.message_handler import MessageHandler


class VotingServer:
    def __init__(self, host: str = "localhost", port: int = 5555):
        self.host = host
        self.port = port
        self.server_socket = None
        self.running = False
        
        self.data_manager = DataManager()
        self.message_handler = MessageHandler(self.data_manager)
        
        # Client tracking
        self.clients = set()
        self.clients_lock = threading.Lock()
        
        print(f"[SERVER] Initializing voting server on {host}:{port}")
    
    def start(self):
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        
        try:
            self.server_socket.bind((self.host, self.port))
            self.server_socket.listen(5)
            self.running = True
            
            print(f"[SERVER] Server started successfully on {self.host}:{self.port}")
            print(f"[SERVER] Waiting for client connections...")
            
            # Start background expiry checker
            expiry_thread = threading.Thread(target=self._expiry_checker_loop, daemon=True)
            expiry_thread.start()
            
            self.accept_connections()
        except Exception as e:
            print(f"[SERVER ERROR] Failed to start server: {e}")
        finally:
            self.shutdown()
    
    def accept_connections(self):
        while self.running:
            try:
                client_socket, address = self.server_socket.accept()
                client_socket.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1) # Disable Nagle's algorithm
                print(f"[SERVER] New connection from {address}")
                
                with self.clients_lock:
                    self.clients.add(client_socket)
                
                client_thread = threading.Thread(
                    target=self.handle_client,
                    args=(client_socket, address),
                    daemon=True
                )
                client_thread.start()
            except Exception as e:
                if self.running:
                    print(f"[SERVER ERROR] Error accepting connection: {e}")
    
    def handle_client(self, client_socket: socket.socket, address):
        print(f"[SERVER] Handling client {address}")
        
        try:
            last_request_time = 0
            request_count = 0
            MAX_REQUESTS_PER_SECOND = 20

            while True:
                message = self._receive_message(client_socket)
                
                if not message:
                    break
                
                # Rate Limiting
                current_time = time.time()
                if current_time - last_request_time < 1.0:
                    request_count += 1
                else:
                    request_count = 1
                    last_request_time = current_time
                
                if request_count > MAX_REQUESTS_PER_SECOND:
                    print(f"[SERVER] Rate limit exceeded for {address}")
                    self._send_message(client_socket, {
                        "type": "error", 
                        "message": "Rate limit exceeded",
                        "request_id": message.get("request_id")
                    })
                    continue
                
                request_type = message.get('type', 'unknown')
                print(f"[SERVER] Received from {address}: {request_type}")
                
                response = self.message_handler.handle_request(message)
                
                # Echo request_id if present so client can match response
                if "request_id" in message:
                    response["request_id"] = message["request_id"]
                
                self._send_message(client_socket, response)
                
                # Broadcast updates if state changed successfully
                if response.get("success", False):
                    if request_type in ["create_poll", "vote_on_poll", "delete_poll", "edit_poll", "poll_status"]:
                        print(f"[SERVER] Broadcasting update due to {request_type}")
                        self.broadcast({
                            "type": "event",
                            "event": "poll_update",
                            "source": request_type,
                            "data": response.get("data")
                        })
                
        except Exception as e:
            print(f"[SERVER ERROR] Error handling client {address}: {e}")
        finally:
            with self.clients_lock:
                self.clients.discard(client_socket)
            try:
                client_socket.close()
            except:
                pass
            print(f"[SERVER] Connection closed with {address}")
    
    def broadcast(self, message: dict):
        """Send a message to all connected clients."""
        with self.clients_lock:
            # Create a copy of the set to iterate safely
            sockets_to_remove = set()
            
            for client_socket in self.clients:
                try:
                    self._send_message(client_socket, message)
                except Exception as e:
                    print(f"[SERVER] Failed to broadcast to client: {e}")
                    sockets_to_remove.add(client_socket)
            
            # Clean up disconnected sockets
            for sock in sockets_to_remove:
                self.clients.discard(sock)
                try:
                    sock.close()
                except:
                    pass

    def _receive_message(self, client_socket: socket.socket) -> dict:
        try:
            length_data = client_socket.recv(4)
            if not length_data:
                return None
            
            message_length = struct.unpack('!I', length_data)[0]
            
            chunks = []
            bytes_received = 0
            while bytes_received < message_length:
                chunk = client_socket.recv(min(message_length - bytes_received, 4096))
                if not chunk:
                    return None
                chunks.append(chunk)
                bytes_received += len(chunk)
            
            message_data = b''.join(chunks)
            return json.loads(message_data.decode('utf-8'))
        except Exception as e:
            print(f"[SERVER ERROR] Error receiving message: {e}")
            return None
    
    def _send_message(self, client_socket: socket.socket, message: dict):
        try:
            message_data = json.dumps(message).encode('utf-8')
            message_length = struct.pack('!I', len(message_data))
            client_socket.sendall(message_length + message_data)
        except Exception as e:
            # Re-raise to be handled by caller (handle_client or broadcast)
            raise e
    
    def _expiry_checker_loop(self):
        """Periodically check for and close expired polls."""
        print("[SERVER] Starting poll expiry checker thread")
        while self.running:
            try:
                closed_polls = self.data_manager.auto_close_expired_polls()
                
                for poll in closed_polls:
                    print(f"[SERVER] Poll {poll['id']} expired. Broadcasting closure.")
                    self.broadcast({
                        "type": "event",
                        "event": "poll_update",
                        "source": "poll_status",
                        "data": poll
                    })
                
                # Check every 5 seconds
                time.sleep(5)
            except Exception as e:
                print(f"[SERVER ERROR] Expiry checker error: {e}")
                time.sleep(10) # Wait longer on error
    
    def shutdown(self):
        print("[SERVER] Shutting down server...")
        self.running = False
        
        with self.clients_lock:
            for client_socket in self.clients:
                try:
                    client_socket.close()
                except:
                    pass
            self.clients.clear()
            
        if self.server_socket:
            self.server_socket.close()
        print("[SERVER] Server stopped")


if __name__ == "__main__":
    server = VotingServer()
    try:
        server.start()
    except KeyboardInterrupt:
        print("\n[SERVER] Received shutdown signal")
        server.shutdown()
