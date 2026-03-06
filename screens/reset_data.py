import json
import os

def reset_system():
    data_dir = "data"
    
    # Files to reset
    users_file = os.path.join(data_dir, "users.json")
    polls_file = os.path.join(data_dir, "polls.json")
    votes_file = os.path.join(data_dir, "votes.json")
    history_file = os.path.join(data_dir, "history.json")
    
    print("Starting system reset...")
    
    # 1. Reset Users (Keep Admin)
    try:
        if os.path.exists(users_file):
            with open(users_file, 'r') as f:
                users = json.load(f)
            
            # Keep only admin
            admin_data = users.get("admin", {
                "password": "admin",
                "role": "ADMIN",
                "voted": False
            })
            
            # Reset admin's voted status
            admin_data["voted"] = False
            
            with open(users_file, 'w') as f:
                json.dump({"admin": admin_data}, f, indent=2)
            print("✓ Users reset (Admin kept)")
    except Exception as e:
        print(f"Error resetting users: {e}")

    # 2. Reset Polls
    try:
        with open(polls_file, 'w') as f:
            json.dump([], f, indent=2)
        print("✓ Polls cleared")
    except Exception as e:
        print(f"Error clearing polls: {e}")

    # 3. Reset Votes
    try:
        initial_votes = {
            "Candidate A": 0,
            "Candidate B": 0,
            "Candidate C": 0
        }
        with open(votes_file, 'w') as f:
            json.dump(initial_votes, f, indent=2)
        print("✓ Votes reset to default")
    except Exception as e:
        print(f"Error resetting votes: {e}")

    # 4. Reset History
    try:
        with open(history_file, 'w') as f:
            json.dump({}, f, indent=2)
        print("✓ History cleared")
    except Exception as e:
        print(f"Error clearing history: {e}")

    print("\nSystem successfully reset!")

if __name__ == "__main__":
    reset_system()
