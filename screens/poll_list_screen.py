import customtkinter as ctk
from tkinter import messagebox


class PollListScreen(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self.polls = []
        
        self.configure(fg_color="#1a1a1a")
        
        # Header - EXACT MATCH to Admin Dashboard
        self.header_frame = ctk.CTkFrame(self, fg_color="#2b2b2b", corner_radius=0)
        self.header_frame.pack(fill="x", padx=0, pady=0)
        
        title_label = ctk.CTkLabel(
            self.header_frame,
            text="Available Polls",
            font=("Helvetica", 24, "bold"),
            text_color="#4CAF50"
        )
        title_label.pack(side="left", padx=30, pady=20)
        
        back_btn = ctk.CTkButton(
            self.header_frame,
            text="Back",
            command=self.go_back,
            width=100,
            height=30,
            fg_color="#666666",
            hover_color="#555555"
        )
        back_btn.pack(side="right", padx=30, pady=20)

        # Main Content - EXACT MATCH to Admin Dashboard
        self.main_frame = ctk.CTkScrollableFrame(self, fg_color="#1a1a1a")
        self.main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        self.polls_container = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        self.polls_container.pack(fill="both", expand=True)
        self.poll_cards = {} # poll_id -> card_widget
    
    def on_show(self):
        self.load_polls()
    
    def handle_fast_update(self, source: str, data: Any):
        if source == "create_poll":
            # Add new poll to the top if it doesn't exist
            poll = data
            if poll["id"] not in self.poll_cards:
                # Basic visibility check
                is_creator = (poll.get("creator") == self.app.current_user)
                if self.app.user_role == "ADMIN" or poll.get("status") == "OPEN" or is_creator:
                    self.create_poll_card(poll, position="top")
        
        elif source == "delete_poll":
            # Remove poll card
            poll_id = data
            if poll_id in self.poll_cards:
                self.poll_cards[poll_id].destroy()
                del self.poll_cards[poll_id]
                
        elif source in ["vote_on_poll", "edit_poll", "poll_status"]:
            # Update existing card
            poll = data
            if poll["id"] in self.poll_cards:
                existing_card = self.poll_cards[poll["id"]]
                
                # Re-apply Visibility Filter
                is_creator = (poll.get("creator") == self.app.current_user)
                if self.app.user_role != "ADMIN" and poll.get("status") == "CLOSED" and not is_creator:
                    # Not visible anymore - remove it
                    existing_card.destroy()
                    del self.poll_cards[poll["id"]]
                else:
                    # Refresh in-place
                    self.create_poll_card(poll, existing_card=existing_card)
            else:
                # If not currently in cards, maybe it should be now (e.g. was CLOSED, now OPEN)
                is_creator = (poll.get("creator") == self.app.current_user)
                if self.app.user_role == "ADMIN" or poll.get("status") == "OPEN" or is_creator:
                    # Add it back to the list
                    self.create_poll_card(poll)
    
    def load_polls(self):
        for widget in self.polls_container.winfo_children():
            widget.destroy()
        self.poll_cards = {}
        
        # Show loading message
        self.show_status_message("Loading polls...", "#AAAAAA")
            
        def do_request():
            return self.app.socket_client.send_request({
                "type": "get_polls",
                "username": self.app.current_user
            })
            
        def on_done(response):
            # Clear loading message
            for widget in self.polls_container.winfo_children():
                widget.destroy()
                
            if response and response.get("success"):
                self.polls = response.get("polls", [])
                
                if self.polls:
                    for poll in self.polls:
                        # Visibility Filter
                        is_creator = (poll.get("creator") == self.app.current_user)
                        if self.app.user_role != "ADMIN" and poll.get("status") == "CLOSED" and not is_creator:
                            continue
                            
                        self.create_poll_card(poll)
                else:
                    self.show_status_message("No polls available.\nCreate one or wait for others!", "#888888")
            else:
                self.show_status_message("Failed to load polls.", "#ff4444")
                
        self.app.run_in_background(do_request, on_done)
    
    def show_status_message(self, message: str, color: str):
        label = ctk.CTkLabel(
            self.polls_container,
            text=message,
            font=("Helvetica", 16),
            text_color=color
        )
        label.pack(pady=40)
        self.update_idletasks()
    
    def create_poll_card(self, poll, position="bottom", before_widget=None, existing_card=None):
        if existing_card:
            card = existing_card
            # Clear internal contents only
            for child in card.winfo_children():
                child.destroy()
        else:
            # Card - EXACT MATCH to Admin Dashboard
            card = ctk.CTkFrame(self.polls_container, fg_color="#2b2b2b", corner_radius=10)
            
            if before_widget:
                card.pack(fill="x", pady=10, before=before_widget)
            elif position == "top":
                children = self.polls_container.winfo_children()
                if children and len(children) > 1: # new one is already a child
                    card.pack(fill="x", pady=10, before=children[0] if children[0] != card else (children[1] if len(children) > 1 else None))
                else:
                    card.pack(fill="x", pady=10)
            else:
                card.pack(fill="x", pady=10)
                
            self.poll_cards[poll["id"]] = card
        
        # Info Row - EXACT MATCH to Admin Dashboard
        info_frame = ctk.CTkFrame(card, fg_color="transparent")
        info_frame.pack(fill="x", padx=15, pady=15)
        
        status = poll.get("status", "OPEN")
        status_color = "#4CAF50" if status == "OPEN" else "#f44336"
        
        # Only show status label for Admin or Creator
        if self.app.user_role == "ADMIN" or poll.get("creator") == self.app.current_user:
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
        
        # Expiration Info
        expires_at = poll.get("expires_at")
        if expires_at:
            if poll.get("is_expired"):
                time_text = "EXPIRED"
                time_color = "#f44336"
            else:
                # Basic countdown display from server's perspective
                time_text = f"Ends: {expires_at}"
                time_color = "#AAAAAA"
                
            ctk.CTkLabel(
                info_frame,
                text=time_text,
                text_color=time_color,
                font=("Helvetica", 12, "italic")
            ).pack(side="left", padx=20)

        ctk.CTkLabel(
            info_frame,
            text=f"Creator: {poll['creator']}",
            text_color="#888888",
            font=("Helvetica", 12)
        ).pack(side="right")
        
        # Actions Row - EXACT MATCH to Admin Dashboard
        actions_frame = ctk.CTkFrame(card, fg_color="transparent")
        actions_frame.pack(fill="x", padx=15, pady=(0, 15))
        
        is_creator = (poll["creator"] == self.app.current_user)
        has_voted = poll.get("has_voted", False)
        
        # Button 1: Open Poll / Close Poll (for creators) OR Open Poll (for voting)
        if is_creator:
            # Creator sees Open/Close button - EXACT MATCH to Admin
            is_expired = poll.get("is_expired", False)
            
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
        else:
            # Non-creator can vote if poll is OPEN and they haven't voted
            if status == "OPEN" and not has_voted:
                ctk.CTkButton(
                    actions_frame,
                    text="Vote",
                    command=lambda p=poll: self.select_poll(p),
                    width=100,
                    height=30,
                    fg_color="#4CAF50",
                    font=("Helvetica", 12)
                ).pack(side="left", padx=(0, 10))
            elif status == "OPEN" and has_voted:
                ctk.CTkButton(
                    actions_frame,
                    text="Edit Vote",
                    command=lambda p=poll: self.select_poll(p),
                    width=100,
                    height=30,
                    fg_color="#FF9800",
                    hover_color="#F57C00",
                    font=("Helvetica", 12)
                ).pack(side="left", padx=(0, 10))
        
        # Button 2: View Results - EXACT MATCH
        ctk.CTkButton(
            actions_frame,
            text="View Results",
            command=lambda p=poll: self.view_results(p),
            width=100,
            height=30,
            fg_color="#2196F3",
            font=("Helvetica", 12)
        ).pack(side="left", padx=(0, 10))
        
        # Button 3: Edit (only for creator and admin)
        if is_creator or self.app.user_role == "ADMIN":
            edit_state = "disabled" if poll.get("is_expired") else "normal"
            edit_color = "#444444" if poll.get("is_expired") else "#FF9800"
            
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
        
        # Button 4: Delete (only for creator and admin) - EXACT MATCH
        if is_creator or self.app.user_role == "ADMIN":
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
            # Note: real-time sync will handle the list update
                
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
            # Note: real-time sync will handle the list update
                
        self.app.run_in_background(do_request, on_done)

    def select_poll(self, poll):
        self.app.selected_poll = poll
        self.app.show_screen("voting")
    
    def view_results(self, poll):
        self.app.selected_poll_id = poll["id"]
        self.app.show_screen("poll_results")
    
    def edit_poll(self, poll):
        self.app.selected_poll = poll
        self.app.show_screen("edit_poll")
    
    def go_back(self):
        if self.app.user_role == "ADMIN":
            self.app.show_screen("admin_dashboard")
        else:
            self.app.show_screen("choice")

