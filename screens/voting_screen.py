import customtkinter as ctk


class VotingScreen(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self.selected_option = None
        self.option_buttons = {}
        
        self.configure(fg_color="#1a1a1a")
        
        # Header - EXACT MATCH to Admin Dashboard
        header_frame = ctk.CTkFrame(self, fg_color="#2b2b2b", corner_radius=0)
        header_frame.pack(fill="x", padx=0, pady=0)
        
        title_label = ctk.CTkLabel(
            header_frame,
            text="Vote on Poll",
            font=("Helvetica", 24, "bold"),
            text_color="#4CAF50"
        )
        title_label.pack(side="left", padx=30, pady=20)
        
        back_btn = ctk.CTkButton(
            header_frame,
            text="Back",
            command=self.go_back,
            width=100,
            height=30,
            fg_color="#666666",
            hover_color="#555555"
        )
        back_btn.pack(side="right", padx=30, pady=20)
        
        # Main Content
        self.main_frame = ctk.CTkScrollableFrame(self, fg_color="#1a1a1a")
        self.main_frame.pack(fill="both", expand=True, padx=20, pady=0)
        
        # 1. Question Card
        self.question_card = ctk.CTkFrame(self.main_frame, fg_color="#2b2b2b", corner_radius=10)
        self.question_card.pack(fill="x", pady=(10, 40), anchor="n")
        
        self.question_label = ctk.CTkLabel(
            self.question_card,
            text="",
            font=("Helvetica", 18, "bold"),
            text_color="#ffffff",
            wraplength=700,
            anchor="center",
            justify="center"
        )
        self.question_label.pack(fill="x", padx=20, pady=25)
        
        # 2. Info Container
        self.info_container = ctk.CTkFrame(self.main_frame, fg_color="transparent", height=0)
        self.info_container.pack(fill="x", pady=0, anchor="n")

        # 3. Options Container
        self.options_container = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        self.options_container.pack(fill="x", pady=0, anchor="n")
        
        # 4. Message & Submit
        self.message_label = ctk.CTkLabel(
            self.main_frame,
            text="",
            font=("Helvetica", 12),
            text_color="#ff4444"
        )
        self.message_label.pack(pady=0, anchor="n")
        
        self.submit_btn = ctk.CTkButton(
            self.main_frame,
            text="Submit Vote",
            command=self.submit_vote,
            width=180,
            height=50,
            font=("Helvetica", 16, "bold"),
            fg_color="#4CAF50",
            hover_color="#45a049",
            state="disabled"
        )
        self.submit_btn.pack(pady=(5, 20), anchor="n")
    
    def on_show(self):
        try:
            self.selected_option = None
            self.message_label.configure(text="")
            
            # Reset scrolling to top
            self.main_frame._parent_canvas.yview_moveto(0)
            
            # Clear info container
            for widget in self.info_container.winfo_children():
                widget.destroy()
            
            if hasattr(self.app, 'selected_poll') and self.app.selected_poll:
                poll = self.app.selected_poll
                self.question_label.configure(text=poll.get("question", "Unknown Question"))
                
                # Expiration check
                expires_at = poll.get("expires_at")
                if expires_at:
                    is_expired = poll.get("is_expired", False)
                    color = "#f44336" if is_expired else "#AAAAAA"
                    text = f"Deadline: {expires_at}" + (" (EXPIRED)" if is_expired else "")
                    
                    expiry_label = ctk.CTkLabel(
                        self.info_container,
                        text=text,
                        font=("Helvetica", 14, "italic"),
                        text_color=color
                    )
                    expiry_label.pack(fill="x", pady=(0, 10))
                
                self.load_options(poll.get("options", []))
            else:
                self.question_label.configure(text="No poll selected")
                self.load_options([])
        except Exception as e:
            print(f"Error in VotingScreen.on_show: {e}")
            self.question_label.configure(text=f"Error loading poll: {e}")
            self.load_options([])
    
    def handle_fast_update(self, source: str, data: Any):
        if not hasattr(self.app, 'selected_poll') or not self.app.selected_poll:
            return
            
        poll = self.app.selected_poll
        poll_id = poll.get("id")
        
        if source in ["edit_poll", "poll_status"]:
            new_poll_data = data
            if new_poll_data["id"] == poll_id:
                # Update local data
                self.app.selected_poll = new_poll_data
                
                if new_poll_data.get("status") == "CLOSED":
                    messagebox.showinfo("Poll Closed", "This poll has been closed.")
                    self.go_back()
                else:
                    # Update question if edited
                    self.question_label.configure(text=new_poll_data.get("question", ""))
                    # Re-show to update options (could be faster but this is safe)
                    self.on_show()
                    
        elif source == "delete_poll":
            deleted_id = data
            if deleted_id == poll_id:
                messagebox.showinfo("Poll Deleted", "This poll has been deleted.")
                self.go_back()
    
    def load_options(self, options):
        # Filter duplicates to prevent visual bugs with legacy data
        if options:
            options = list(dict.fromkeys(options))
            
        for widget in self.options_container.winfo_children():
            widget.destroy()
        
        self.option_buttons = {}
        
        if not options:
            no_options_label = ctk.CTkLabel(
                self.options_container,
                text="No options available",
                font=("Helvetica", 14),
                text_color="#888888"
            )
            no_options_label.pack(pady=20)
            return
        
        for i, option in enumerate(options):
            # Re-introduce choice cards
            option_card = ctk.CTkFrame(self.options_container, fg_color="#2b2b2b", corner_radius=10)
            option_card.pack(fill="x", pady=(2 if i == 0 else 5, 5))
            
            option_key = str(option)
            
            btn = ctk.CTkButton(
                option_card,
                text=option_key,
                command=lambda opt=option_key: self.select_option(opt),
                height=50,
                font=("Helvetica", 16),
                fg_color="#333333",
                hover_color="#444444",
                border_width=2,
                border_color="#555555",
                corner_radius=10
            )
            btn.pack(fill="x", padx=10, pady=10)
            self.option_buttons[option_key] = btn
        
        self.submit_btn.configure(state="disabled")
        self.update_idletasks()
    
    def select_option(self, option):
        print(f"DEBUG: Selected option: {option}")
        self.selected_option = option
        
        for opt, btn in self.option_buttons.items():
            if opt == option:
                btn.configure(
                    fg_color="#4CAF50",
                    border_color="#4CAF50",
                    text_color="#ffffff"
                )
            else:
                btn.configure(
                    fg_color="#333333",
                    border_color="#555555",
                    text_color="#ffffff"
                )
        
        self.submit_btn.configure(state="normal")
    
    def submit_vote(self):
        if not self.selected_option:
            self.message_label.configure(
                text="Please select an option",
                text_color="#ff4444"
            )
            return
        
        if not hasattr(self.app, 'selected_poll') or not self.app.selected_poll:
            self.message_label.configure(
                text="No poll selected",
                text_color="#ff4444"
            )
            return
            
        # Disable button and show status
        self.submit_btn.configure(state="disabled", text="Submitting...")
        self.message_label.configure(text="Sending vote to server...", text_color="#AAAAAA")
        
        def do_request():
            return self.app.socket_client.send_request({
                "type": "vote_on_poll",
                "poll_id": self.app.selected_poll["id"],
                "username": self.app.current_user,
                "option": self.selected_option
            })
            
        def on_done(response):
            # Re-enable button
            self.submit_btn.configure(state="normal", text="Submit Vote")
            
            if response.get("success"):
                self.app.show_screen("confirmation")
            else:
                self.message_label.configure(
                    text=response.get("message", "Vote failed"),
                    text_color="#ff4444"
                )
                
        self.app.run_in_background(do_request, on_done)
    
    def go_back(self):
        if self.app.user_role == "ADMIN":
            self.app.show_screen("admin_dashboard")
        else:
            self.app.show_screen("choice")
