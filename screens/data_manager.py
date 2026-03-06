import json
import os
import threading
import hashlib
from datetime import datetime
from typing import Dict, Any, Optional


class DataManager:
    def __init__(self, data_dir: str = "data"):
        self.data_dir = data_dir
        self.users_file = os.path.join(data_dir, "users.json")
        self.votes_file = os.path.join(data_dir, "votes.json")
        self.history_file = os.path.join(data_dir, "history.json")
        self.polls_file = os.path.join(data_dir, "polls.json")
        
        self.users_lock = threading.Lock()
        self.votes_lock = threading.Lock()
        self.history_lock = threading.Lock()
        self.polls_lock = threading.Lock()
        
        self._initialize_files()
    
    def _initialize_files(self):
        os.makedirs(self.data_dir, exist_ok=True)
        
        if not os.path.exists(self.users_file):
            with open(self.users_file, 'w') as f:
                # Initialize with admin user
                json.dump({
                    "admin": {
                        "password": self._hash_password("admin"),
                        "role": "ADMIN",
                        "voted": False
                    }
                }, f, indent=2)
        
        if not os.path.exists(self.votes_file):
            with open(self.votes_file, 'w') as f:
                json.dump({
                    "Candidate A": 0,
                    "Candidate B": 0,
                    "Candidate C": 0
                }, f)
        
        if not os.path.exists(self.history_file):
            with open(self.history_file, 'w') as f:
                json.dump({}, f)
        
        if not os.path.exists(self.polls_file):
            with open(self.polls_file, 'w') as f:
                json.dump([], f)
        
        # Ensure admin user exists and has correct role
        try:
            with self.users_lock:
                with open(self.users_file, 'r') as f:
                    users = json.load(f)
                
                if "admin" not in users or users["admin"].get("role") != "ADMIN":
                    users["admin"] = {
                        "password": self._hash_password("admin"),
                        "role": "ADMIN",
                        "voted": False
                    }
                    with open(self.users_file, 'w') as f:
                        json.dump(users, f, indent=2)
        except Exception as e:
            print(f"Error initializing admin: {e}")
    
    def _load_json(self, filepath: str, lock: threading.Lock) -> Dict[str, Any]:
        with lock:
            try:
                with open(filepath, 'r') as f:
                    return json.load(f)
            except (json.JSONDecodeError, FileNotFoundError):
                return {}
    
    def _save_json(self, filepath: str, data: Dict[str, Any], lock: threading.Lock):
        with lock:
            with open(filepath, 'w') as f:
                json.dump(data, f, indent=2)

    def _hash_password(self, password: str) -> str:
        """Create a SHA-256 hash of the password."""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def load_users(self) -> Dict[str, Any]:
        return self._load_json(self.users_file, self.users_lock)
    
    def save_users(self, data: Dict[str, Any]):
        self._save_json(self.users_file, data, self.users_lock)
    
    def load_votes(self) -> Dict[str, int]:
        return self._load_json(self.votes_file, self.votes_lock)
    
    def save_votes(self, data: Dict[str, int]):
        self._save_json(self.votes_file, data, self.votes_lock)
    
    def load_history(self) -> Dict[str, Any]:
        return self._load_json(self.history_file, self.history_lock)
    
    def save_history(self, data: Dict[str, Any]):
        self._save_json(self.history_file, data, self.history_lock)
    
    def register_user(self, username: str, password: str, role: str = "User") -> tuple[bool, str]:
        users = self.load_users()
        
        if username in users:
            return False, "Username is already taken"
        
        # Convert role from client ("User"/"Admin") to internal ("USER"/"ADMIN")
        internal_role = "ADMIN" if role == "Admin" else "USER"
        
        # Enforce "only one admin" rule
        if internal_role == "ADMIN":
            if any(u.get("role") == "ADMIN" for u in users.values()):
                return False, "An administrator already exists"
        
        users[username] = {
            "password": self._hash_password(password),
            "role": internal_role,
            "voted": False
        }
        
        self.save_users(users)
        return True, "Registration successful"
    
    def authenticate(self, username: str, password: str) -> tuple[bool, str]:
        users = self.load_users()
        
        stored_pw = users[username]["password"]
        hashed_pw = self._hash_password(password)
        
        # Check for hashed match
        if stored_pw == hashed_pw:
            role = users[username].get("role", "USER")
            return True, "Login successful", role
            
        # Legacy support: Check for plain-text match and auto-migrate
        if stored_pw == password:
            print(f"DEBUG: Migrating plain-text password for user: {username}")
            users[username]["password"] = hashed_pw
            self.save_users(users)
            
            role = users[username].get("role", "USER")
            return True, "Login successful (Migrated)", role
            
        return False, "Invalid username or password", None
    
    def has_voted(self, username: str) -> bool:
        users = self.load_users()
        return users.get(username, {}).get("voted", False)
    
    def record_vote(self, username: str, candidate: str) -> tuple[bool, str]:
        if self.has_voted(username):
            return False, "You have already voted"
        
        valid_candidates = ["Candidate A", "Candidate B", "Candidate C"]
        if candidate not in valid_candidates:
            return False, "Invalid candidate"
        
        users = self.load_users()
        votes = self.load_votes()
        history = self.load_history()
        
        if username not in users:
            return False, "User not found"
        
        users[username]["voted"] = True
        votes[candidate] = votes.get(candidate, 0) + 1
        history[username] = {
            "candidate": candidate,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        
        self.save_users(users)
        self.save_votes(votes)
        self.save_history(history)
        
        return True, "Vote recorded successfully"
    
    def get_user_history(self, username: str) -> Optional[Dict[str, Any]]:
        history = self.load_history()
        return history.get(username)
    
    def load_polls(self) -> list:
        return self._load_json(self.polls_file, self.polls_lock)
    
    def save_polls(self, data: list):
        self._save_json(self.polls_file, data, self.polls_lock)
    
    def create_poll(self, creator: str, question: str, options: list, duration_hours: Optional[float] = None) -> tuple[bool, str]:
        polls = self.load_polls()
        
        # Sanitize inputs
        clean_question = question.strip()
        clean_options = [str(opt).strip() for opt in options if str(opt).strip()]
        
        # Check for duplicate question (case-insensitive)
        if any(p.get("question", "").strip().lower() == clean_question.lower() for p in polls):
            return False, "A poll with this question already exists"

        if not clean_question or len(clean_options) < 2:
             return False, "Invalid poll data"

        # robust ID generation: max(id) + 1 to prevent duplicates after deletion
        if polls:
            poll_id = max(p["id"] for p in polls) + 1
        else:
            poll_id = 1
            
        expires_at = None
        if duration_hours is not None and duration_hours > 0:
            from datetime import timedelta
            expires_at = (datetime.now() + timedelta(hours=duration_hours)).strftime("%Y-%m-%d %H:%M:%S")

        new_poll = {
            "id": poll_id,
            "creator": creator,
            "question": clean_question,
            "options": clean_options,
            "votes": {option: [] for option in clean_options},
            "voters": [],
            "status": "OPEN",
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "expires_at": expires_at
        }
        
        polls.append(new_poll)
        self.save_polls(polls)
        
        return True, "Poll created successfully", new_poll
    
    def is_poll_expired(self, poll: dict) -> bool:
        expires_at_str = poll.get("expires_at")
        if not expires_at_str:
            return False
            
        try:
            expires_at = datetime.strptime(expires_at_str, "%Y-%m-%d %H:%M:%S")
            return datetime.now() > expires_at
        except ValueError:
            return False

    def _enrich_poll_data(self, poll: dict, username: str) -> dict:
        """Add calculated fields for the UI."""
        is_expired = self.is_poll_expired(poll)
        return {
            "id": poll.get("id"),
            "question": poll.get("question", "Unknown Question"),
            "options": poll.get("options", []),
            "creator": poll.get("creator", "Unknown"),
            "status": poll.get("status", "OPEN") if not is_expired else "CLOSED",
            "expires_at": poll.get("expires_at"),
            "is_expired": is_expired,
            "has_voted": username in poll.get("voters", []) if poll.get("voters") is not None else False,
            "votes": poll.get("votes", {}),
            "voters": poll.get("voters", [])
        }

    def get_available_polls(self, username: str) -> list:
        users = self.load_users()
        user_data = users.get(username, {})
        is_admin = user_data.get("role") == "ADMIN"
        
        polls = self.load_polls()
        available_polls = []
        
        for poll in polls:
            enriched = self._enrich_poll_data(poll, username)
            
            # For non-admins, hide expired or closed polls
            if not is_admin:
                if enriched["is_expired"] or poll.get("status") == "CLOSED":
                    continue
                
            available_polls.append(enriched)
        
        return available_polls
    
    def vote_on_poll(self, poll_id: int, username: str, option: str) -> tuple[bool, str]:
        polls = self.load_polls()
        
        for poll in polls:
            if poll["id"] == poll_id:
                if self.is_poll_expired(poll):
                    return False, "Poll is closed or expired"

                if username == poll["creator"]:
                    return False, "You cannot vote on your own poll"
                
                # Check for existing vote to allow change
                already_voted = username in poll.get("voters", [])
                
                # Robust matching: Strip whitespace from both sides
                clean_option = str(option).strip()
                stored_options = [str(o).strip() for o in poll["options"]]
                
                if clean_option not in stored_options:
                    return False, f"Invalid option: {clean_option}"
                
                # Find the exact key in the dictionary that matches the cleaned option
                target_key = next((k for k in poll["votes"].keys() if str(k).strip() == clean_option), None)
                
                if not target_key:
                    return False, "Option key mismatch"

                if already_voted:
                    # Remove previous vote from poll
                    for opt_key, voters in poll["votes"].items():
                        if isinstance(voters, list) and username in voters:
                            voters.remove(username)
                    
                    history = self.load_history()
                    if username in history:
                        # Remove previous entries for this poll from history
                        history[username] = [entry for entry in history[username] if entry.get("poll_id") != poll_id]
                        self.save_history(history)
                else:
                    poll["voters"].append(username)

                # Record the new vote in the poll
                if isinstance(poll["votes"][target_key], int):
                    poll["votes"][target_key] = []
                poll["votes"][target_key].append(username)
                
                self.save_polls(polls)
                
                history = self.load_history()
                if username not in history:
                    history[username] = []
                if not isinstance(history[username], list):
                    history[username] = [history[username]]
                
                history[username].append({
                    "poll_id": poll_id,
                    "question": poll["question"],
                    "option": target_key, # Save the exact original key
                    "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                })
                
                self.save_history(history)
                enriched = self._enrich_poll_data(poll, username)
                return True, "Vote recorded successfully", enriched
        
        return False, "Poll not found", None

    def update_poll(self, poll_id: int, username: str, question: str, options: list, duration_hours: Optional[float] = None) -> tuple[bool, str]:
        polls = self.load_polls()
        
        for i, poll in enumerate(polls):
            if poll["id"] == poll_id:
                # Check permissions
                users = self.load_users()
                user_role = users.get(username, {}).get("role", "USER")
                
                if poll["creator"] != username and user_role != "ADMIN":
                    return False, "Permission denied", None
                
                # Prevent editing of finalized polls
                if self.is_poll_expired(poll):
                    return False, "Cannot edit poll: Duration has already ended", None
                
                # Update question
                poll["question"] = question

                # Update expiration if duration provided
                if duration_hours is not None:
                    if duration_hours > 0:
                        from datetime import timedelta
                        # Calculate from current time
                        poll["expires_at"] = (datetime.now() + timedelta(hours=duration_hours)).strftime("%Y-%m-%d %H:%M:%S")
                    else:
                        poll["expires_at"] = None
                
                # Rebuild votes mapping
                new_votes = {}
                old_votes = poll.get("votes", {})
                
                for opt in options:
                    clean_opt = str(opt).strip()
                    if clean_opt:
                        if clean_opt in old_votes:
                            new_votes[clean_opt] = old_votes[clean_opt]
                        else:
                            found_key = next((k for k in old_votes.keys() if str(k).strip() == clean_opt), None)
                            if found_key:
                                new_votes[clean_opt] = old_votes[found_key]
                            else:
                                new_votes[clean_opt] = []
                
                poll["options"] = [str(o).strip() for o in options if str(o).strip()]
                poll["votes"] = new_votes
                
                self.save_polls(polls)
                enriched = self._enrich_poll_data(poll, username)
                return True, "Poll updated successfully", enriched
        
        return False, "Poll not found", None

    def delete_poll(self, poll_id: int, username: str) -> tuple[bool, str]:
        polls = self.load_polls()
        
        for i, poll in enumerate(polls):
            if poll["id"] == poll_id:
                
                # Check permissions
                users = self.load_users()
                is_admin = users.get(username, {}).get("role") == "ADMIN"
                
                if poll["creator"] != username and not is_admin:
                    return False, "Permission denied"
                
                polls.pop(i)
                self.save_polls(polls)
                return True, "Poll deleted successfully", poll_id
        
        return False, "Poll not found", None

    def update_poll_status(self, poll_id: int, username: str, status: str) -> tuple[bool, str]:
        polls = self.load_polls()
        
        # Check permissions
        users = self.load_users()
        is_admin = users.get(username, {}).get("role") == "ADMIN"
        
        for poll in polls:
            if poll["id"] == poll_id:
                if poll["creator"] != username and not is_admin:
                    return False, "Permission denied", None
                
                # Prevent re-opening if duration is ended
                if status == "OPEN" and self.is_poll_expired(poll):
                    return False, "Cannot open poll: Duration has already ended", None
                    
                poll["status"] = status
                self.save_polls(polls)
                enriched = self._enrich_poll_data(poll, username)
                return True, f"Poll {status.lower()} successfully", enriched
        
        return False, "Poll not found", None

    def get_poll_results(self, poll_id: int) -> Optional[Dict[str, Any]]:
        polls = self.load_polls()
        
        for poll in polls:
            if poll["id"] == poll_id:
                # Calculate totals from lists
                votes_data = poll["votes"]
                if votes_data and isinstance(next(iter(votes_data.values())), int):
                    # Handle legacy int format if present
                    total_votes = sum(votes_data.values())
                    final_votes = {k: {"count": v, "voters": []} for k, v in votes_data.items()}
                else: 
                    # New list format
                    total_votes = sum(len(voters) for voters in votes_data.values())
                    final_votes = {k: {"count": len(v), "voters": v} for k, v in votes_data.items()}
                
                return {
                    "id": poll["id"],
                    "question": poll["question"],
                    "options": poll["options"],
                    "votes": final_votes,
                    "total_votes": total_votes,
                    "creator": poll["creator"],
                    "status": poll.get("status", "OPEN")
                }
        
        return None

    def auto_close_expired_polls(self) -> list:
        """Scan all polls and close those that are expired but still marked as OPEN."""
        polls = self.load_polls()
        closed_polls = []
        changed = False
        
        for poll in polls:
            if poll.get("status") == "OPEN" and self.is_poll_expired(poll):
                poll["status"] = "CLOSED"
                closed_polls.append(poll)
                changed = True
        
        if changed:
            self.save_polls(polls)
            
        return closed_polls
