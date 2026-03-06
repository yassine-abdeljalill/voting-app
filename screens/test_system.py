import socket
import json
import struct
import time
import threading

def send_request(sock, data):
    message_data = json.dumps(data).encode('utf-8')
    message_length = struct.pack('!I', len(message_data))
    sock.sendall(message_length + message_data)
    
    length_data = sock.recv(4)
    response_length = struct.unpack('!I', length_data)[0]
    
    chunks = []
    bytes_received = 0
    while bytes_received < response_length:
        chunk = sock.recv(min(response_length - bytes_received, 4096))
        chunks.append(chunk)
        bytes_received += len(chunk)
    
    response_data = b''.join(chunks)
    return json.loads(response_data.decode('utf-8'))

def test_poll_system():
    print("=" * 60)
    print("POLL SYSTEM - AUTOMATED TEST")
    print("=" * 60)
    
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        sock.connect(('localhost', 5555))
        print("✓ Connected to server")
    except ConnectionRefusedError:
        print("Failed to connect. Is server running?")
        return
    
    # 1. Register User
    username = f"user_{int(time.time())}"
    print(f"\nTEST 1: Register {username}")
    res = send_request(sock, {
        "type": "register",
        "username": username,
        "password": "password"
    })
    print(f"Result: {res}")
    
    # 2. Login
    print(f"\nTEST 2: Login {username}")
    res = send_request(sock, {
        "type": "login",
        "username": username,
        "password": "password"
    })
    print(f"Result: {res}")
    
    # 3. Create Poll
    print("\nTEST 3: Create Poll")
    res = send_request(sock, {
        "type": "create_poll",
        "creator": username,
        "question": "Favorite Color?",
        "options": ["Red", "Blue", "Green"]
    })
    print(f"Result: {res}")
    
    # 4. Get Polls
    print("\nTEST 4: Get Polls")
    res = send_request(sock, {
        "type": "get_polls",
        "username": username
    })
    print(f"Result: {res}")
    polls = res.get("polls", [])
    if not polls:
        print("No polls found!")
        return
        
    poll_id = polls[0]["id"]
    print(f"Found Poll ID: {poll_id}")
    
    # 5. Vote on Poll
    print(f"\nTEST 5: Vote on Poll {poll_id} (Option: Blue)")
    res = send_request(sock, {
        "type": "vote_on_poll",
        "poll_id": poll_id,
        "username": username,
        "option": "Blue"
    })
    print(f"Result: {res}")
    
    # 6. Vote Again (Should Fail)
    print("\nTEST 6: Vote Again (Constraint Check)")
    res = send_request(sock, {
        "type": "vote_on_poll",
        "poll_id": poll_id,
        "username": username,
        "option": "Red"
    })
    print(f"Result: {res}")
    
    # 7. Check History
    print("\nTEST 7: Check History")
    res = send_request(sock, {
        "type": "history",
        "username": username
    })
    print(f"Result: {res}")
    
    sock.close()
    print("\n" + "=" * 60)
    print("TEST COMPLETE")
    print("=" * 60)

if __name__ == "__main__":
    test_poll_system()
