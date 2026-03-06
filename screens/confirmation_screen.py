import customtkinter as ctk


class ConfirmationScreen(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        
        self.configure(fg_color="#1a1a1a")
        
        # Header - EXACT MATCH to Admin Dashboard
        header_frame = ctk.CTkFrame(self, fg_color="#2b2b2b", corner_radius=0)
        header_frame.pack(fill="x", padx=0, pady=0)
        
        title_label = ctk.CTkLabel(
            header_frame,
            text="Vote Confirmation",
            font=("Helvetica", 24, "bold"),
            text_color="#4CAF50"
        )
        title_label.pack(side="left", padx=30, pady=20)
        
        # Main Content - EXACT MATCH to Admin Dashboard
        main_frame = ctk.CTkScrollableFrame(self, fg_color="#1a1a1a")
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Success Card - refined for better aesthetics
        success_card = ctk.CTkFrame(main_frame, fg_color="#2b2b2b", corner_radius=20)
        success_card.pack(pady=60, padx=20)
        
        message_label = ctk.CTkLabel(
            success_card,
            text="Vote Submitted!",
            font=("Helvetica", 32, "bold"),
            text_color="#4CAF50"
        )
        message_label.pack(pady=(50, 15), padx=60)
        
        subtitle_label = ctk.CTkLabel(
            success_card,
            text="Your vote has been successfully recorded.\nThank you for participating!",
            font=("Helvetica", 16),
            text_color="#cccccc",
            justify="center"
        )
        subtitle_label.pack(pady=(0, 40), padx=60)
        
        back_btn = ctk.CTkButton(
            success_card,
            text="Back to Dashboard",
            command=self.go_to_dashboard,
            width=280,
            height=55,
            font=("Helvetica", 18, "bold"),
            fg_color="#4CAF50",
            hover_color="#45a049",
            corner_radius=10
        )
        back_btn.pack(pady=(0, 50), padx=60)
    
    def go_to_dashboard(self):
        self.app.show_screen("poll_list")
