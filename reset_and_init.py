
import os
import json
import hashlib
from screens.data_manager import DataManager

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def reset_and_init():
    data_dir = "data"
    dm = DataManager(data_dir)
    
    print("--- Resetting Data ---")
    
    # 1. Reset Users (keep only default admin)
    users = {
        "admin": {
            "password": hash_password("admin"),
            "role": "ADMIN",
            "voted": False
        }
    }
    with open(os.path.join(data_dir, "users.json"), 'w') as f:
        json.dump(users, f, indent=2)
    print("Users reset: only 'admin' remains.")
    
    # 2. Reset Votes, History, and Polls
    with open(os.path.join(data_dir, "votes.json"), 'w') as f:
        json.dump({"Candidate A": 0, "Candidate B": 0, "Candidate C": 0}, f, indent=2)
    
    with open(os.path.join(data_dir, "history.json"), 'w') as f:
        json.dump({}, f, indent=2)
        
    with open(os.path.join(data_dir, "polls.json"), 'w') as f:
        json.dump([], f, indent=2)
    
    print("Votes, history, and polls cleared.")
    
    print("\n--- Creating 3 Admin Polls ---")
    
    polls_to_create = [
        {
            "question": "What is your favorite programming language?",
            "options": ["Python", "JavaScript", "C++", "Java"]
        },
        {
            "question": "Which theme should we use for the next UI?",
            "options": ["Modern Dark", "Glassmorphism", "Minimalist Light"]
        },
        {
            "question": "How often should we hold team meetings?",
            "options": ["Daily", "Weekly", "Bi-weekly", "Monthly"]
        }
    ]
    
    for poll in polls_to_create:
        success, msg, data = dm.create_poll("admin", poll["question"], poll["options"], duration_hours=24)
        if success:
            print(f"Created Poll: {poll['question']}")
        else:
            print(f"Failed to create poll: {poll['question']} - {msg}")

if __name__ == "__main__":
    reset_and_init()
