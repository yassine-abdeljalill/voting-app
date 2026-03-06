import socket
import json
import struct
import threading
import time
import uuid

def receive_messages(sock, name):
    try:
        while True:
            length_data = sock.recv(4)
            if not length_data:
                break
            message_length = struct.unpack('!I', length_data)[0]
            message_data = sock.recv(message_length)
            message = json.loads(message_data.decode('utf-8'))
            
            if message.get("type") == "event":
                print(f"[{name}] RECEIVED EVENT: {message}")
            elif "request_id" in message:
                print(f"[{name}] RECEIVED RESPONSE: {message.get('type')} (ID: {message.get('request_id')})")
    except Exception as e:
        print(f"[{name}] Error: {e}")

def send_request(sock, data):
    data["request_id"] = str(uuid.uuid4())
    msg = json.dumps(data).encode('utf-8')
    sock.sendall(struct.pack('!I', len(msg)) + msg)

def run_test():
    # Client A (Listener)
    sock_a = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock_a.connect(('localhost', 5555))
    threading.Thread(target=receive_messages, args=(sock_a, "Client A"), daemon=True).start()
    
    # Client B (Actor)
    sock_b = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock_b.connect(('localhost', 5555))
    threading.Thread(target=receive_messages, args=(sock_b, "Client B"), daemon=True).start()
    
    time.sleep(1)
    
    # Register/Login needed? Assuming server doesn't enforce login for connection but for actions yes.
    # Let's try to create a poll as admin default
    print("Client B logging in...")
    send_request(sock_b, {"type": "login", "username": "admin", "password": "admin"})
    time.sleep(1)
    
    print("Client B creating poll...")
    send_request(sock_b, {
        "type": "create_poll",
        "creator": "admin",
        "question": f"Test Poll {uuid.uuid4()}",
        "options": ["Option 1", "Option 2"]
    })
    
    time.sleep(2)
    print("Test finished.")
    sock_a.close()
    sock_b.close()

if __name__ == "__main__":
    run_test()
