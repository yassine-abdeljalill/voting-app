from datetime import datetime
import customtkinter as ctk
from tkinter import messagebox

class AdminDashboardScreen(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self.polls = []
        self.poll_cards = {} # poll_id -> card_widget
        
        self.configure(fg_color="#1a1a1a")
        
        # Header
        self.header_frame = ctk.CTkFrame(self, fg_color="#2b2b2b", corner_radius=0)
        self.header_frame.pack(fill="x", padx=0, pady=0)
        
        title_label = ctk.CTkLabel(
            self.header_frame,
            text="Admin Dashboard",
            font=("Helvetica", 24, "bold"),
            text_color="#4CAF50"
        )
        title_label.pack(side="left", padx=30, pady=20)
        
        logout_btn = ctk.CTkButton(
            self.header_frame,
            text="Logout",
            command=self.logout,
            width=100,
            height=30,
            fg_color="#f44336",
            hover_color="#da190b"
        )
        logout_btn.pack(side="right", padx=30, pady=20)

        # Main Content
        self.main_frame = ctk.CTkScrollableFrame(self, fg_color="#1a1a1a")
        self.main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        action_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        action_frame.pack(fill="x", pady=(0, 20))
        
        create_btn = ctk.CTkButton(
            action_frame,
            text="+ Create New Poll",
            command=self.go_to_create_poll,
            width=150,
            fg_color="#4CAF50",
            hover_color="#45a049"
        )
        create_btn.pack(side="right")
        
        self.polls_container = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        self.polls_container.pack(fill="both", expand=True)

    def on_show(self):
        self.load_polls()

    def handle_fast_update(self, source: str, data: any):
        """Update individual cards without refreshing the entire list."""
        if source == "create_poll":
            poll = data
            if poll["id"] not in self.poll_cards:
                self.create_poll_card(poll, position="top")
        
        elif source == "delete_poll":
            poll_id = data
            if poll_id in self.poll_cards:
                self.poll_cards[poll_id].destroy()
                del self.poll_cards[poll_id]
                
        elif source in ["vote_on_poll", "edit_poll", "poll_status"]:
            poll = data
            if poll["id"] in self.poll_cards:
                existing_card = self.poll_cards[poll["id"]]
                # Refresh in-place
                self.create_poll_card(poll, existing_card=existing_card)
            else:
                self.create_poll_card(poll)

    def logout(self):
        self.app.current_user = None
        self.app.user_role = None
        self.app.show_screen("login")

    def go_to_create_poll(self):
        self.app.show_screen("create_poll")

    def load_polls(self):
        for widget in self.polls_container.winfo_children():
            widget.destroy()
        self.poll_cards = {}
            
        loading_label = ctk.CTkLabel(self.polls_container, text="Loading polls...", text_color="#AAAAAA")
        loading_label.pack(pady=20)
            
        def do_request():
            return self.app.socket_client.send_request({
                "type": "get_polls",
                "username": self.app.current_user
            })
            
        def on_done(response):
            for widget in self.polls_container.winfo_children():
                widget.destroy()
                
            if response and response.get("success"):
                polls = response.get("polls", [])
                if polls:
                    for poll in polls:
                        self.create_poll_card(poll)
                else:
                    ctk.CTkLabel(self.polls_container, text="No polls found.", text_color="#888888").pack(pady=20)
            else:
                msg = response.get("message", "Failed to load polls.") if response else "Server not responding."
                ctk.CTkLabel(self.polls_container, text=msg, text_color="#ff4444").pack(pady=20)
                
        self.app.run_in_background(do_request, on_done)

    def create_poll_card(self, poll, position="bottom", before_widget=None, existing_card=None):
        if existing_card:
            card = existing_card
            # Clear internal contents only
            for child in card.winfo_children():
                child.destroy()
        else:
            card = ctk.CTkFrame(self.polls_container, fg_color="#2b2b2b", corner_radius=10)
            
            if before_widget:
                card.pack(fill="x", pady=10, before=before_widget)
            elif position == "top":
                children = self.polls_container.winfo_children()
                if children and len(children) > 1: # new card is already a child
                    card.pack(fill="x", pady=10, before=children[0] if children[0] != card else (children[1] if len(children) > 1 else None))
                else:
                    card.pack(fill="x", pady=10)
            else:
                card.pack(fill="x", pady=10)
                
            self.poll_cards[poll["id"]] = card
        
        # Info Row
        info_frame = ctk.CTkFrame(card, fg_color="transparent")
        info_frame.pack(fill="x", padx=15, pady=15)
        
        status = poll.get("status", "OPEN")
        status_color = "#4CAF50" if status == "OPEN" else "#f44336"
        
        ctk.CTkLabel(
            info_frame, 
            text=f"[{status}]", 
            text_color=status_color,
            font=("Helvetica", 12, "bold")
        ).pack(side="left", padx=(0, 10))
        
        ctk.CTkLabel(
            info_frame, 
            text=poll["question"], 
            font=("Helvetica", 16, "bold"),
            text_color="#ffffff"
        ).pack(side="left")
        
        ctk.CTkLabel(
            info_frame,
            text=f"Creator: {poll['creator']}",
            text_color="#888888",
            font=("Helvetica", 12)
        ).pack(side="right")
        
        # Actions Row
        actions_frame = ctk.CTkFrame(card, fg_color="transparent")
        actions_frame.pack(fill="x", padx=15, pady=(0, 15))
        
        # Toggle Open/Close
        is_expired = poll.get("is_expired", False)
        toggle_text = "Close Poll" if status == "OPEN" else "Open Poll"
        toggle_color = "#f44336" if status == "OPEN" else "#4CAF50"
        
        # Determine if button should be enabled
        # Can always close an open poll.
        # Can only open a closed poll if it's NOT expired.
        button_state = "normal"
        if is_expired:
            button_state = "disabled"
            toggle_text = "Finalized"
            toggle_color = "#444444"
        elif status == "CLOSED":
            toggle_text = "Open Poll"
            toggle_color = "#4CAF50"
        else:
            toggle_text = "Close Poll"
            toggle_color = "#f44336"

        ctk.CTkButton(
            actions_frame,
            text=toggle_text,
            command=lambda p=poll: self.toggle_status(p),
            width=100,
            height=30,
            fg_color=toggle_color,
            font=("Helvetica", 12),
            state=button_state
        ).pack(side="left", padx=(0, 10))
        
        ctk.CTkButton(
            actions_frame,
            text="View Results",
            command=lambda p=poll: self.view_results(p),
            width=100,
            height=30,
            fg_color="#2196F3",
            font=("Helvetica", 12)
        ).pack(side="left", padx=(0, 10))
        
        # Edit Button - NEW for Admin
        edit_state = "disabled" if is_expired else "normal"
        edit_color = "#444444" if is_expired else "#FF9800"
        
        ctk.CTkButton(
            actions_frame,
            text="Edit",
            command=lambda p=poll: self.edit_poll(p),
            width=80,
            height=30,
            fg_color=edit_color,
            hover_color="#F57C00",
            font=("Helvetica", 12),
            state=edit_state
        ).pack(side="left", padx=(0, 10))
        
        ctk.CTkButton(
            actions_frame,
            text="Delete",
            command=lambda p=poll: self.delete_poll(p),
            width=80,
            height=30,
            fg_color="#333333",
            hover_color="#550000",
            border_width=1,
            border_color="#f44336",
            text_color="#f44336",
            font=("Helvetica", 12)
        ).pack(side="right")

    def toggle_status(self, poll):
        new_status = "CLOSED" if poll.get("status", "OPEN") == "OPEN" else "OPEN"
        
        def do_request():
            return self.app.socket_client.send_request({
                "type": "poll_status",
                "poll_id": poll["id"],
                "username": self.app.current_user,
                "status": new_status
            })
            
        def on_done(response):
            if not response.get("success"):
                messagebox.showerror("Error", response.get("message", "Failed to update status"))
            # Fast update/list refresh handled by sync
                
        self.app.run_in_background(do_request, on_done)

    def delete_poll(self, poll):
        if not messagebox.askyesno("Confirm Delete", f"Delete poll '{poll['question']}'?"):
            return
            
        def do_request():
            return self.app.socket_client.send_request({
                "type": "delete_poll",
                "poll_id": poll["id"],
                "username": self.app.current_user
            })
            
        def on_done(response):
            if not response.get("success"):
                messagebox.showerror("Error", response.get("message", "Failed to delete poll"))
            # Fast update/list refresh handled by sync
                
        self.app.run_in_background(do_request, on_done)

    def view_results(self, poll):
        self.app.selected_poll_id = poll["id"]
        self.app.show_screen("poll_results")

    def edit_poll(self, poll):
        self.app.selected_poll = poll
        self.app.show_screen("edit_poll")
