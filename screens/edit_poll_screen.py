import customtkinter as ctk
from tkinter import messagebox


class EditPollScreen(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self.option_entries = []
        self.poll = None
        
        self.configure(fg_color="#1a1a1a")
        
        # Header - EXACT MATCH to Admin Dashboard
        header_frame = ctk.CTkFrame(self, fg_color="#2b2b2b", corner_radius=0)
        header_frame.pack(fill="x", padx=0, pady=0)
        
        title_label = ctk.CTkLabel(
            header_frame,
            text="Edit Poll",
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
        
        # Main Content - EXACT MATCH to Admin Dashboard
        main_frame = ctk.CTkScrollableFrame(self, fg_color="#1a1a1a")
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Form Card
        form_card = ctk.CTkFrame(main_frame, fg_color="#2b2b2b", corner_radius=10)
        form_card.pack(fill="x", pady=10)
        
        # Question Section
        question_label = ctk.CTkLabel(
            form_card,
            text="Poll Question:",
            font=("Helvetica", 16, "bold"),
            text_color="#ffffff",
            anchor="w"
        )
        question_label.pack(fill="x", padx=20, pady=(20, 5))
        
        self.question_entry = ctk.CTkEntry(
            form_card,
            placeholder_text="What is your poll about?",
            height=50,
            font=("Helvetica", 14)
        )
        self.question_entry.pack(fill="x", padx=20, pady=(0, 20))
        
        # Duration Section
        duration_label = ctk.CTkLabel(
            form_card,
            text="Update Duration (from now):",
            font=("Helvetica", 16, "bold"),
            text_color="#ffffff",
            anchor="w"
        )
        duration_label.pack(fill="x", padx=20, pady=(10, 5))
        
        self.duration_map = {
            "1 Minute": 1/60,
            "5 Minutes": 5/60,
            "1 Hour": 1,
            "6 Hours": 6,
            "12 Hours": 12,
            "24 Hours": 24,
            "3 Days": 72,
            "No Limit": 0,
            "Keep Current": -1
        }
        
        self.duration_var = ctk.StringVar(value="Keep Current")
        self.duration_menu = ctk.CTkOptionMenu(
            form_card,
            values=list(self.duration_map.keys()),
            variable=self.duration_var,
            width=200,
            height=35,
            font=("Helvetica", 13),
            fg_color="#666666",
            button_color="#555555"
        )
        self.duration_menu.pack(padx=20, pady=(0, 20), anchor="w")

        # Options Section
        options_label = ctk.CTkLabel(
            form_card,
            text="Poll Options (Add at least 2):",
            font=("Helvetica", 16, "bold"),
            text_color="#ffffff",
            anchor="w"
        )
        options_label.pack(fill="x", padx=20, pady=(10, 5))
        
        self.options_container = ctk.CTkFrame(form_card, fg_color="transparent")
        self.options_container.pack(fill="x", padx=20, pady=10)
        
        add_option_btn = ctk.CTkButton(
            form_card,
            text="+ Add Another Option",
            command=self.add_option_field,
            width=200,
            height=35,
            font=("Helvetica", 13),
            fg_color="#666666",
            hover_color="#555555"
        )
        add_option_btn.pack(pady=10)
        
        self.message_label = ctk.CTkLabel(
            form_card,
            text="",
            font=("Helvetica", 12),
            text_color="#ff4444"
        )
        self.message_label.pack(pady=10)
        
        # Action Button
        self.save_btn = ctk.CTkButton(
            form_card,
            text="Save Changes",
            command=self.save_poll,
            width=180,
            height=50,
            font=("Helvetica", 16, "bold"),
            fg_color="#FF9800",
            hover_color="#F57C00"
        )
        self.save_btn.pack(pady=(20, 30))
    
    def on_show(self):
        self.message_label.configure(text="")
        self.duration_var.set("Keep Current")
        if hasattr(self.app, 'selected_poll') and self.app.selected_poll:
            self.poll = self.app.selected_poll
            self.load_poll_data()
    
    def load_poll_data(self):
        # Clear old entries
        for widget in self.options_container.winfo_children():
            widget.destroy()
        self.option_entries = []
        
        # Load question
        self.question_entry.delete(0, "end")
        self.question_entry.insert(0, self.poll.get("question", ""))
        
        # Load options
        options = self.poll.get("options", [])
        for option in options:
            self.add_option_field(option)
        
        # Ensure at least 2 option fields
        while len(self.option_entries) < 2:
            self.add_option_field()
    
    def add_option_field(self, value=""):
        if len(self.option_entries) >= 6:
            self.show_message("Maximum of 6 options allowed", error=True)
            return

        option_frame = ctk.CTkFrame(self.options_container, fg_color="transparent")
        option_frame.pack(fill="x", pady=5)
        
        option_num = len(self.option_entries) + 1
        
        entry = ctk.CTkEntry(
            option_frame,
            placeholder_text=f"Option {option_num}",
            height=40,
            font=("Helvetica", 14)
        )
        entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
        
        if value:
            entry.insert(0, value)
        
        if len(self.option_entries) >= 2:
            remove_btn = ctk.CTkButton(
                option_frame,
                text="✕",
                command=lambda: self.remove_option_field(option_frame, entry),
                width=40,
                height=40,
                font=("Helvetica", 16),
                fg_color="#f44336",
                hover_color="#da190b"
            )
            remove_btn.pack(side="left")
        
        self.option_entries.append(entry)
    
    def remove_option_field(self, frame, entry):
        if len(self.option_entries) > 2:
            frame.destroy()
            self.option_entries.remove(entry)
            self.update_option_placeholders()
    
    def update_option_placeholders(self):
        for i, entry in enumerate(self.option_entries):
            entry.configure(placeholder_text=f"Option {i + 1}")
    
    def save_poll(self):
        question = self.question_entry.get().strip()
        options = [entry.get().strip() for entry in self.option_entries if entry.get().strip()]
        duration_text = self.duration_var.get()
        duration_hours = self.duration_map.get(duration_text, -1)
        
        if not question:
            self.show_message("Please enter a poll question", error=True)
            return
        
        if len(options) < 2:
            self.show_message("Please provide at least 2 options", error=True)
            return
        
        if len(options) > 6:
            self.show_message("Maximum of 6 options allowed", error=True)
            return
            
        if len(options) != len(set(options)):
            self.show_message("Duplicate options are not allowed", error=True)
            return
        
        request_data = {
            "type": "edit_poll",
            "poll_id": self.poll["id"],
            "username": self.app.current_user,
            "question": question,
            "options": options
        }
        
        self.show_message("Updating poll...", error=False)
        self.save_btn.configure(state="disabled")
            
        def do_request():
            return self.app.socket_client.send_request(request_data)
        
        def on_done(response):
            self.save_btn.configure(state="normal")
            if response.get("success"):
                self.show_message("Poll updated successfully!", error=False)
                
                def redirect():
                    if self.app.user_role == "ADMIN":
                        self.app.show_screen("admin_dashboard")
                    else:
                        self.app.show_screen("poll_list")
                        
                self.app.after(1500, redirect)
            else:
                self.show_message(response.get("message", "Failed to update poll"), error=True)
                
        self.app.run_in_background(do_request, on_done)
    
    def show_message(self, message: str, error: bool = True):
        self.message_label.configure(
            text=message,
            text_color="#ff4444" if error else "#4CAF50"
        )
        # Clear message after 3 seconds
        self.app.after(3000, lambda: self.message_label.configure(text="") if self.message_label.cget("text") == message else None)
    
    def go_back(self):
        self.app.go_back()
