import customtkinter as ctk


class DashboardScreen(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        
        self.configure(fg_color="#1a1a1a")
        
        # Header - EXACT MATCH to Admin Dashboard
        header_frame = ctk.CTkFrame(self, fg_color="#2b2b2b", corner_radius=0)
        header_frame.pack(fill="x", padx=0, pady=0)
        
        self.welcome_label = ctk.CTkLabel(
            header_frame,
            text="Dashboard",
            font=("Helvetica", 24, "bold"),
            text_color="#4CAF50"
        )
        self.welcome_label.pack(side="left", padx=30, pady=20)
        
        logout_btn = ctk.CTkButton(
            header_frame,
            text="Logout",
            command=self.logout,
            width=100,
            height=30,
            fg_color="#f44336",
            hover_color="#da190b"
        )
        logout_btn.pack(side="right", padx=30, pady=20)
        
        # Main Content - EXACT MATCH to Admin Dashboard
        main_frame = ctk.CTkScrollableFrame(self, fg_color="#1a1a1a")
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Status Card - like poll cards
        status_card = ctk.CTkFrame(main_frame, fg_color="#2b2b2b", corner_radius=10)
        status_card.pack(fill="x", pady=10)
        
        self.status_label = ctk.CTkLabel(
            status_card,
            text="",
            font=("Helvetica", 16),
            text_color="#ffffff"
        )
        self.status_label.pack(pady=30, padx=20)
        
        # Action Buttons Card
        actions_card = ctk.CTkFrame(main_frame, fg_color="#2b2b2b", corner_radius=10)
        actions_card.pack(fill="x", pady=10)
        
        button_container = ctk.CTkFrame(actions_card, fg_color="transparent")
        button_container.pack(pady=20, padx=20)
        
        self.vote_btn = ctk.CTkButton(
            button_container,
            text="Cast Your Vote",
            command=self.go_to_voting,
            width=280,
            height=50,
            font=("Helvetica", 16, "bold"),
            fg_color="#4CAF50",
            hover_color="#45a049"
        )
        self.vote_btn.pack(pady=10)
        
        history_btn = ctk.CTkButton(
            button_container,
            text="My Vote History",
            command=self.go_to_history,
            width=280,
            height=50,
            font=("Helvetica", 16, "bold"),
            fg_color="#2196F3",
            hover_color="#1976D2"
        )
        history_btn.pack(pady=10)
        
        back_btn = ctk.CTkButton(
            button_container,
            text="Back",
            command=self.go_back,
            width=280,
            height=50,
            font=("Helvetica", 16, "bold"),
            fg_color="#666666",
            hover_color="#555555"
        )
        back_btn.pack(pady=10)
    
    def on_show(self):
        if self.app.current_user:
            self.welcome_label.configure(text=f"Welcome, {self.app.current_user}!")
            self.update_status()
    
    def update_status(self):
        self.status_label.configure(text="Checking status...", text_color="#AAAAAA")
        
        def do_request():
            return self.app.socket_client.send_request({
                "type": "dashboard",
                "username": self.app.current_user
            })
            
        def on_done(response):
            if response.get("success"):
                voted = response.get("voted", False)
                if voted:
                    self.status_label.configure(
                        text="✓ You have already voted",
                        text_color="#4CAF50"
                    )
                    self.vote_btn.configure(state="disabled", fg_color="#666666")
                else:
                    self.status_label.configure(
                        text="⚠ You have not voted yet",
                        text_color="#FFC107"
                    )
                    self.vote_btn.configure(state="normal", fg_color="#4CAF50")
            else:
                self.status_label.configure(text="Failed to load status", text_color="#ff4444")
                
        self.app.run_in_background(do_request, on_done)
    
    def go_to_voting(self):
        self.app.show_screen("poll_list")
    
    def go_to_history(self):
        self.app.show_screen("history")
    
    def go_back(self):
        self.app.show_screen("choice")
    
    def logout(self):
        self.app.current_user = None
        self.app.show_screen("login")
