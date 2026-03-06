import customtkinter as ctk


class HistoryScreen(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        
        self.configure(fg_color="#1a1a1a")
        
        # Header - EXACT MATCH to Admin Dashboard
        header_frame = ctk.CTkFrame(self, fg_color="#2b2b2b", corner_radius=0)
        header_frame.pack(fill="x", padx=0, pady=0)
        
        title_label = ctk.CTkLabel(
            header_frame,
            text="Vote History",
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
        
        self.history_container = ctk.CTkFrame(main_frame, fg_color="transparent")
        self.history_container.pack(fill="both", expand=True)
        
        self.no_history_label = ctk.CTkLabel(
            self.history_container,
            text="",
            font=("Helvetica", 14),
            text_color="#888888"
        )
    
    def on_show(self):
        self.load_history()
    
    def load_history(self):
        for widget in self.history_container.winfo_children():
            widget.destroy()
            
        loading_label = ctk.CTkLabel(
            self.history_container,
            text="Loading history...",
            font=("Helvetica", 14),
            text_color="#AAAAAA"
        )
        loading_label.pack(pady=20)
        
        def do_request():
            return self.app.socket_client.send_request({
                "type": "history",
                "username": self.app.current_user
            })
            
        def on_done(response):
            for widget in self.history_container.winfo_children():
                widget.destroy()
                
            if response.get("success") and response.get("data"):
                data = response["data"]
                if isinstance(data, list) and len(data) > 0:
                    for vote in data:
                        self.create_vote_card(vote)
                else:
                    self.show_no_history()
            else:
                self.show_no_history()

        self.app.run_in_background(do_request, on_done)
        
    def show_no_history(self):
        self.no_history_label = ctk.CTkLabel(
            self.history_container,
            text="No voting history found.\nYou haven't voted yet.",
            font=("Helvetica", 16),
            text_color="#888888"
        )
        self.no_history_label.pack(pady=40)
    
    def create_vote_card(self, vote):
        """Create a card for each vote - EXACT MATCH to poll cards"""
        card = ctk.CTkFrame(self.history_container, fg_color="#2b2b2b", corner_radius=10)
        card.pack(fill="x", pady=10)
        
        # Info Row - same structure as poll cards
        info_frame = ctk.CTkFrame(card, fg_color="transparent")
        info_frame.pack(fill="x", padx=15, pady=15)
        
        ctk.CTkLabel(
            info_frame,
            text=vote.get("question", "Unknown Poll"),
            font=("Helvetica", 16, "bold"),
            text_color="#ffffff"
        ).pack(side="left")
        
        ctk.CTkLabel(
            info_frame,
            text=vote.get("timestamp", "N/A"),
            font=("Helvetica", 12),
            text_color="#888888"
        ).pack(side="right")
        
        # Vote details - like actions row
        details_frame = ctk.CTkFrame(card, fg_color="transparent")
        details_frame.pack(fill="x", padx=15, pady=(0, 15))
        
        ctk.CTkLabel(
            details_frame,
            text=f"Your vote: {vote.get('option', vote.get('candidate', 'N/A'))}",
            font=("Helvetica", 14),
            text_color="#4CAF50"
        ).pack(side="left")
    
    def go_back(self):
        self.app.go_back()
