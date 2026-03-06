import json
from typing import Dict, Any
from .data_manager import DataManager


class MessageHandler:
    def __init__(self, data_manager: DataManager):
        self.data_manager = data_manager
    
    def handle_request(self, message: Dict[str, Any]) -> Dict[str, Any]:
        request_type = message.get("type")
        
        try:
            if request_type == "login":
                return self._handle_login(message)
            elif request_type == "register":
                return self._handle_register(message)
            elif request_type == "dashboard":
                return self._handle_dashboard(message)
            elif request_type == "vote":
                return self._handle_vote(message)
            elif request_type == "history":
                return self._handle_history(message)
            elif request_type == "create_poll":
                return self._handle_create_poll(message)
            elif request_type == "get_polls":
                return self._handle_get_polls(message)
            elif request_type == "vote_on_poll":
                return self._handle_vote_on_poll(message)
            elif request_type == "delete_poll":
                return self._handle_delete_poll(message)
            elif request_type == "poll_status":
                return self._handle_poll_status(message)
            elif request_type == "edit_poll":
                return self._handle_edit_poll(message)
            elif request_type == "get_poll_results":
                return self._handle_get_poll_results(message)
            else:
                return {"success": False, "message": "Unknown request type"}
        except Exception as e:
            print(f"[HANDLER ERROR] {e}")
            return {"success": False, "message": f"Server processing error: {str(e)}"}
    
    def _handle_login(self, message: Dict[str, Any]) -> Dict[str, Any]:
        username = message.get("username", "")
        password = message.get("password", "")
        
        if not username or not password:
            return {"success": False, "message": "Username and password required"}
        
        success, msg, role = self.data_manager.authenticate(username, password)
        return {"success": success, "message": msg, "role": role}
    
    def _handle_register(self, message: Dict[str, Any]) -> Dict[str, Any]:
        username = message.get("username", "")
        password = message.get("password", "")
        role = message.get("role", "User") # Extract role from client
        
        if not username or not password:
            return {"success": False, "message": "Username and password required"}
        
        if len(username) < 3:
            return {"success": False, "message": "Username must be at least 3 characters"}
        
        if len(password) < 4:
            return {"success": False, "message": "Password must be at least 4 characters"}
        
        success, msg = self.data_manager.register_user(username, password, role)
        return {"success": success, "message": msg}
    
    def _handle_dashboard(self, message: Dict[str, Any]) -> Dict[str, Any]:
        username = message.get("username", "")
        
        if not username:
            return {"success": False, "message": "Username required"}
        
        voted = self.data_manager.has_voted(username)
        status_msg = "You already voted" if voted else "You have not voted yet"
        
        return {
            "success": True,
            "voted": voted,
            "message": status_msg
        }
    
    def _handle_vote(self, message: Dict[str, Any]) -> Dict[str, Any]:
        username = message.get("username", "")
        candidate = message.get("candidate", "")
        
        if not username or not candidate:
            return {"success": False, "message": "Username and candidate required"}
        
        success, msg = self.data_manager.record_vote(username, candidate)
        return {"success": success, "message": msg}
    
    def _handle_history(self, message: Dict[str, Any]) -> Dict[str, Any]:
        username = message.get("username", "")
        
        if not username:
            return {"success": False, "message": "Username required"}
        
        history = self.data_manager.get_user_history(username)
        
        if history:
            return {
                "success": True,
                "data": history
            }
        else:
            return {
                "success": True,
                "data": None,
                "message": "No voting history found"
            }
    
    def _handle_create_poll(self, message: Dict[str, Any]) -> Dict[str, Any]:
        creator = message.get("creator", "")
        question = message.get("question", "")
        options = message.get("options", [])
        duration_hours = message.get("duration_hours")
        
        if not creator or not question or not options:
            return {"success": False, "message": "Creator, question, and options required"}
        
        if len(options) < 2:
            return {"success": False, "message": "At least 2 options required"}
        
        if len(options) > 6:
            return {"success": False, "message": "Maximum of 6 options allowed"}
        
        success, msg, poll_data = self.data_manager.create_poll(creator, question, options, duration_hours)
        return {"success": success, "message": msg, "data": poll_data}
    
    def _handle_get_polls(self, message: Dict[str, Any]) -> Dict[str, Any]:
        username = message.get("username", "")
        
        if not username:
            return {"success": False, "message": "Username required"}
        
        polls = self.data_manager.get_available_polls(username)
        return {
            "success": True,
            "polls": polls
        }
    
    def _handle_vote_on_poll(self, message: Dict[str, Any]) -> Dict[str, Any]:
        poll_id = message.get("poll_id")
        username = message.get("username", "")
        option = message.get("option", "")
        
        if poll_id is None or not username or not option:
            return {"success": False, "message": "Poll ID, username, and option required"}
        
        success, msg, poll_data = self.data_manager.vote_on_poll(poll_id, username, option)
        return {"success": success, "message": msg, "data": poll_data}

    def _handle_delete_poll(self, message: Dict[str, Any]) -> Dict[str, Any]:
        poll_id = message.get("poll_id")
        username = message.get("username", "")
        
        if poll_id is None or not username:
            return {"success": False, "message": "Poll ID and username required"}
        
        success, msg, deleted_id = self.data_manager.delete_poll(poll_id, username)
        return {"success": success, "message": msg, "data": deleted_id}

    def _handle_poll_status(self, message: Dict[str, Any]) -> Dict[str, Any]:
        poll_id = message.get("poll_id")
        username = message.get("username", "")
        status = message.get("status") # "OPEN" or "CLOSED"
        
        if poll_id is None or not username or not status:
            return {"success": False, "message": "Missing arguments"}
            
        success, msg, poll_data = self.data_manager.update_poll_status(poll_id, username, status)
        return {"success": success, "message": msg, "data": poll_data}
    
    def _handle_edit_poll(self, message: Dict[str, Any]) -> Dict[str, Any]:
        poll_id = message.get("poll_id")
        username = message.get("username", "")
        question = message.get("question", "")
        options = message.get("options", [])
        duration_hours = message.get("duration_hours")
        
        if poll_id is None or not username or not question or len(options) < 2:
            return {"success": False, "message": "Invalid poll data"}
        
        if len(options) > 6:
            return {"success": False, "message": "Maximum of 6 options allowed"}
        
        success, msg, poll_data = self.data_manager.update_poll(poll_id, username, question, options, duration_hours)
        return {"success": success, "message": msg, "data": poll_data}

    def _handle_get_poll_results(self, message: Dict[str, Any]) -> Dict[str, Any]:
        poll_id = message.get("poll_id")
        
        if poll_id is None:
            return {"success": False, "message": "Poll ID required"}
        
        results = self.data_manager.get_poll_results(poll_id)
        if results:
            return {"success": True, "results": results}
        else:
            return {"success": False, "message": "Poll not found"}
