import customtkinter as ctk
import threading
from screens.socket_client import SocketClient
from screens.login_screen import LoginScreen
from screens.choice_screen import ChoiceScreen
from screens.create_poll_screen import CreatePollScreen
from screens.edit_poll_screen import EditPollScreen
from screens.poll_list_screen import PollListScreen
from screens.poll_results_screen import PollResultsScreen
from screens.dashboard_screen import DashboardScreen
from screens.voting_screen import VotingScreen
from screens.confirmation_screen import ConfirmationScreen
from screens.history_screen import HistoryScreen
from screens.admin_dashboard_screen import AdminDashboardScreen


class VotingClient(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        self.title("Voting System")
        self.geometry("1000x700")
        self.resizable(True, True)
        
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("green")
        
        self.socket_client = SocketClient()
        self.current_user = None
        self.user_role = None
        self.selected_poll = None
        self.navigation_stack = []
        self.current_screen_name = None
        
        success, message = self.socket_client.connect()
        if not success:
            self.show_connection_error(message)
            return
        
        # Register event callback
        self.socket_client.set_event_callback(self.handle_server_event)
        
        self.screens = {}
        self.current_screen = None
        
        self.screens["login"] = LoginScreen(self, self)
        self.screens["choice"] = ChoiceScreen(self, self)
        self.screens["create_poll"] = CreatePollScreen(self, self)
        self.screens["edit_poll"] = EditPollScreen(self, self)
        self.screens["poll_list"] = PollListScreen(self, self)
        self.screens["poll_results"] = PollResultsScreen(self, self)
        self.screens["dashboard"] = DashboardScreen(self, self)
        self.screens["voting"] = VotingScreen(self, self)
        self.screens["confirmation"] = ConfirmationScreen(self, self)
        self.screens["history"] = HistoryScreen(self, self)
        self.screens["admin_dashboard"] = AdminDashboardScreen(self, self)
        
        for screen in self.screens.values():
            screen.place_forget()
        
        self.show_screen("login")
        
        self.protocol("WM_DELETE_WINDOW", self.on_closing)
    
    def run_in_background(self, target, callback=None, *args, **kwargs):
        """Run a task in a background thread and call callback on main thread with result."""
        def wrapper():
            result = target(*args, **kwargs)
            if callback:
                self.after(0, lambda: callback(result))
                
        thread = threading.Thread(target=wrapper, daemon=True)
        thread.start()
        return thread
    
    def show_screen(self, screen_name: str, push_to_history: bool = True):
        # Strict Login Enforcement
        if screen_name != "login" and self.current_user is None:
            print(f"Unauthorized access attempt to {screen_name}. Redirecting to login.")
            screen_name = "login"

        if screen_name in self.screens:
            # Root Screens clear history to prevent infinite loops
            root_screens = ["login", "choice", "admin_dashboard"]
            
            if screen_name in root_screens:
                self.navigation_stack = []
            
            # Tracking history with Stack Trimming
            elif push_to_history and self.current_screen_name and self.current_screen_name != screen_name:
                # If we're navigating "forward" to a screen already in the stack, 
                # we trim the stack to that point instead of adding a duplicate.
                if screen_name in self.navigation_stack:
                    idx = self.navigation_stack.index(screen_name)
                    self.navigation_stack = self.navigation_stack[:idx]
                else:
                    self.navigation_stack.append(self.current_screen_name)

            if self.current_screen:
                self.current_screen.place_forget()
            
            self.current_screen_name = screen_name
            self.current_screen = self.screens[screen_name]
            self.current_screen.place(relx=0, rely=0, relwidth=1, relheight=1)
            
            if hasattr(self.current_screen, "on_show"):
                self.current_screen.on_show()
            
            # Post-logic "Geometry Kick" with delay: 
            # Ensures all changes from on_show are registered by Aqua before forcing redraw
            def force_paint():
                self.update_idletasks()
                self.geometry(self.geometry())
                self.current_screen.focus_set()
                self.current_screen.lift()
            
            self.after(20, force_paint) # Slightly longer delay for stability
            
            self.update_idletasks()
    
    def go_back(self):
        if self.navigation_stack:
            prev_screen = self.navigation_stack.pop()
            self.show_screen(prev_screen, push_to_history=False)
        else:
            # Default fallback if stack is empty
            if self.current_user:
                self.show_screen("choice")
            else:
                self.show_screen("login")
    
    def show_connection_error(self, message: str):
        error_frame = ctk.CTkFrame(self, fg_color="#1a1a1a")
        error_frame.place(relx=0, rely=0, relwidth=1, relheight=1)
        
        error_label = ctk.CTkLabel(
            error_frame,
            text="Connection Error",
            font=("Helvetica", 28, "bold"),
            text_color="#ff4444"
        )
        error_label.pack(pady=(200, 20))
        
        message_label = ctk.CTkLabel(
            error_frame,
            text=f"{message}\n\nPlease ensure the server is running.",
            font=("Helvetica", 14),
            text_color="#cccccc",
            justify="center"
        )
        message_label.pack(pady=20)
        
        quit_btn = ctk.CTkButton(
            error_frame,
            text="Quit",
            command=self.on_closing,
            width=150,
            height=40,
            font=("Helvetica", 14, "bold"),
            fg_color="#f44336",
            hover_color="#da190b"
        )
        quit_btn.pack(pady=20)
    
    def handle_server_event(self, event: dict):
        if event.get("event") == "poll_update":
            # Schedule UI update on main thread with data
            self.after(0, lambda: self._process_poll_update(event))
            
    def _process_poll_update(self, event: dict):
        current_screen = self.current_screen_name
        source = event.get("source")
        data = event.get("data")
        
        if current_screen == "poll_list":
            if hasattr(self.current_screen, "handle_fast_update"):
                self.current_screen.handle_fast_update(source, data)
            elif hasattr(self.current_screen, "load_polls"):
                self.current_screen.load_polls()
                
        elif current_screen == "poll_results":
            if hasattr(self.current_screen, "handle_fast_update") and hasattr(self, "selected_poll_id"):
                self.current_screen.handle_fast_update(source, data, self.selected_poll_id)
            elif hasattr(self.current_screen, "load_results") and hasattr(self, "selected_poll_id"):
                self.current_screen.load_results(self.selected_poll_id)
                
        elif current_screen == "voting":
            if hasattr(self.current_screen, "handle_fast_update"):
                self.current_screen.handle_fast_update(source, data)
                
        elif current_screen == "admin_dashboard":
            if hasattr(self.current_screen, "handle_fast_update"):
                self.current_screen.handle_fast_update(source, data)
            elif hasattr(self.current_screen, "load_polls"):
                self.current_screen.load_polls()

    def on_closing(self):
        self.socket_client.disconnect()
        self.destroy()


if __name__ == "__main__":
    app = VotingClient()
    app.mainloop()
