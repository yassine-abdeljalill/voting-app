import customtkinter as ctk


class ChoiceScreen(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        
        self.configure(fg_color="#1a1a1a")
        
        content_frame = ctk.CTkFrame(self, fg_color="#2b2b2b", corner_radius=15)
        content_frame.place(relx=0.5, rely=0.5, anchor="center")
        
        self.welcome_label = ctk.CTkLabel(
            content_frame,
            text="",
            font=("Helvetica", 32, "bold"),
            text_color="#4CAF50"
        )
        self.welcome_label.pack(pady=(50, 20))
        
        subtitle_label = ctk.CTkLabel(
            content_frame,
            text="What would you like to do?",
            font=("Helvetica", 16),
            text_color="#cccccc"
        )
        subtitle_label.pack(pady=(0, 40))
        
        vote_btn = ctk.CTkButton(
            content_frame,
            text="Create a New Poll",
            command=self.go_to_create_poll,
            width=350,
            height=70,
            font=("Helvetica", 18, "bold"),
            fg_color="#4CAF50",
            hover_color="#45a049"
        )
        vote_btn.pack(pady=15, padx=60)
        
        submit_vote_btn = ctk.CTkButton(
            content_frame,
            text="Submit Your Vote",
            command=self.go_to_poll_list,
            width=350,
            height=70,
            font=("Helvetica", 18, "bold"),
            fg_color="#2196F3",
            hover_color="#1976D2"
        )
        submit_vote_btn.pack(pady=15, padx=60)
        
        history_btn = ctk.CTkButton(
            content_frame,
            text="My Vote History",
            command=self.go_to_history,
            width=350,
            height=70,
            font=("Helvetica", 18, "bold"),
            fg_color="#9C27B0",
            hover_color="#7B1FA2"
        )
        history_btn.pack(pady=15, padx=60)
        
        logout_btn = ctk.CTkButton(
            content_frame,
            text="Logout",
            command=self.logout,
            width=350,
            height=60,
            font=("Helvetica", 16),
            fg_color="#f44336",
            hover_color="#da190b"
        )
        logout_btn.pack(pady=(30, 50), padx=60)
    
    def on_show(self):
        if self.app.current_user:
            self.welcome_label.configure(text=f"Welcome, {self.app.current_user}!")
    
    def go_to_create_poll(self):
        self.app.show_screen("create_poll")
    
    def go_to_poll_list(self):
        self.app.show_screen("poll_list")
        
    def go_to_history(self):
        self.app.show_screen("history")
    
    def logout(self):
        self.app.current_user = None
        self.app.show_screen("login")
