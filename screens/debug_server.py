import socket
import json
import struct

def send_request(data):
    host = "localhost"
    port = 5555
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        sock.connect((host, port))
        message_data = json.dumps(data).encode('utf-8')
        message_length = struct.pack('!I', len(message_data))
        sock.sendall(message_length + message_data)
        
        length_data = sock.recv(4)
        if not length_data:
            return {"success": False, "message": "No response"}
        response_length = struct.unpack('!I', length_data)[0]
        
        chunks = []
        bytes_received = 0
        while bytes_received < response_length:
            chunk = sock.recv(min(response_length - bytes_received, 4096))
            if not chunk:
                break
            chunks.append(chunk)
            bytes_received += len(chunk)
        
        response_data = b''.join(chunks)
        return json.loads(response_data.decode('utf-8'))
    finally:
        sock.close()

resp = send_request({"type": "get_polls", "username": "admin"})
print(f"Success: {resp.get('success')}")
if not resp.get('success'):
    print(f"Message: {resp.get('message')}")
else:
    print(f"Num polls: {len(resp.get('polls', []))}")
