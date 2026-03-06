import socket
import json
import struct
import time
import threading

def send_request(sock, data):
    try:
        message_data = json.dumps(data).encode('utf-8')
        message_length = struct.pack('!I', len(message_data))
        sock.sendall(message_length + message_data)
        
        length_data = sock.recv(4)
        if not length_data: return None
        response_length = struct.unpack('!I', length_data)[0]
        
        chunks = []
        bytes_received = 0
        while bytes_received < response_length:
            chunk = sock.recv(min(response_length - bytes_received, 4096))
            chunks.append(chunk)
            bytes_received += len(chunk)
        
        response_data = b''.join(chunks)
        return json.loads(response_data.decode('utf-8'))
    except Exception as e:
        print(f"Socket error: {e}")
        return None

def test_extended_system():
    print("=" * 60)
    print("EXTENDED VOTING SYSTEM - AUTOMATED TEST")
    print("=" * 60)
    
    # --- ADMIN FLOW ---
    print("\n[ADMIN] Connecting...")
    admin_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        admin_sock.connect(('localhost', 5555))
    except:
        print("Server not running!")
        return

    print("[ADMIN] Logging in...")
    res = send_request(admin_sock, {
        "type": "login",
        "username": "admin",
        "password": "admin"
    })
    print(f"Login Result: {res}")
    if res.get("role") != "ADMIN":
        print("❌ FAILED: Admin role not assigned")
        return
    print("✓ Admin role verified")

    print("[ADMIN] Creating Poll...")
    poll_q = f"Test Poll {int(time.time())}"
    res = send_request(admin_sock, {
        "type": "create_poll",
        "creator": "admin",
        "question": poll_q,
        "options": ["Opt1", "Opt2"]
    })
    print(f"Create Poll Result: {res}")

    # Get Poll ID
    res = send_request(admin_sock, {"type": "get_polls", "username": "admin"})
    polls = res.get("polls", [])
    target_poll = next((p for p in polls if p["question"] == poll_q), None)
    if not target_poll:
        print("❌ FAILED: Poll not found")
        return
    poll_id = target_poll["id"]
    print(f"✓ Created Poll ID: {poll_id}")

    # --- USER FLOW ---
    print("\n[USER] Connecting...")
    user_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    user_sock.connect(('localhost', 5555))
    
    username = f"voter_{int(time.time())}"
    print(f"[USER] Registering {username}...")
    send_request(user_sock, {"type": "register", "username": username, "password": "pwm"})
    
    print("[USER] Logging in...")
    res = send_request(user_sock, {"type": "login", "username": username, "password": "pwm"})
    if res.get("role") != "USER":
        print(f"❌ FAILED: Expected USER role, got {res.get('role')}")
    else:
        print("✓ User role verified")

    print(f"[USER] Voting on Poll {poll_id}...")
    res = send_request(user_sock, {
        "type": "vote_on_poll",
        "poll_id": poll_id,
        "username": username,
        "option": "Opt1"
    })
    print(f"Vote Result: {res}")

    # --- RESULTS VERIFICATION ---
    print("\n[ADMIN] Checking Results...")
    res = send_request(admin_sock, {
        "type": "get_poll_results",
        "poll_id": poll_id
    })
    print(f"Results: {res}")
    
    votes_data = res.get("results", {}).get("votes", {})
    opt1_data = votes_data.get("Opt1", {})
    if opt1_data.get("count") == 1 and username in opt1_data.get("voters", []):
        print("✓ Vote count and Voter name verified")
    else:
        print("❌ FAILED: Vote verification")

    # --- ADMIN ACTIONS (CLOSE POLL) ---
    print("\n[ADMIN] Closing Poll...")
    res = send_request(admin_sock, {
        "type": "poll_status",
        "poll_id": poll_id,
        "username": "admin",
        "status": "CLOSED"
    })
    print(f"Close Result: {res}")

    # --- USER VOTE FAIL ---
    print("\n[USER] Trying to vote on closed poll...")
    res = send_request(user_sock, {
        "type": "vote_on_poll",
        "poll_id": poll_id,
        "username": username,
        "option": "Opt2"
    })
    print(f"Vote Result (Expected Fail): {res}")
    if not res.get("success") and "closed" in res.get("message", "").lower():
        print("✓ Closed poll rejected vote")
    else:
        print("❌ FAILED: Closed poll check")

    # --- RATE LIMIT TEST ---
    print("\n[TEST] Rate Limit (Sending 10 requests rapidly)...")
    start = time.time()
    for i in range(10):
        res = send_request(user_sock, {"type": "get_polls", "username": username})
        if res and res.get("type") == "error" and "limit" in res.get("message", ""):
            print(f"✓ Rate limit triggered at request {i+1}")
            break
        time.sleep(0.01) # Very fast
    else:
        print("❌ FAILED: Rate limit not triggered")

    admin_sock.close()
    user_sock.close()
    print("\nTest Complete")

if __name__ == "__main__":
    test_extended_system()
