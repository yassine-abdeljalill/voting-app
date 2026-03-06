import customtkinter as ctk


class PollResultsScreen(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        
        self.configure(fg_color="#1a1a1a")
        
        # Header - EXACT MATCH to Admin Dashboard
        header_frame = ctk.CTkFrame(self, fg_color="#2b2b2b", corner_radius=0)
        header_frame.pack(fill="x", padx=0, pady=0)
        
        title_label = ctk.CTkLabel(
            header_frame,
            text="Poll Results",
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
        
        # Question Card
        question_card = ctk.CTkFrame(main_frame, fg_color="#2b2b2b", corner_radius=10)
        question_card.pack(fill="x", pady=10)
        
        self.question_label = ctk.CTkLabel(
            question_card,
            text="",
            font=("Helvetica", 18, "bold"),
            text_color="#ffffff",
            wraplength=800,
            anchor="w"
        )
        self.question_label.pack(fill="x", padx=20, pady=20)
        
        # User Vote Info
        self.user_vote_label = ctk.CTkLabel(
            main_frame,
            text="",
            font=("Helvetica", 14),
            text_color="#2196F3"
        )
        self.user_vote_label.pack(pady=(10, 0))
        
        # Results Container
        self.results_container = ctk.CTkFrame(main_frame, fg_color="transparent")
        self.results_container.pack(fill="both", expand=True, pady=10)
    
    def on_show(self):
        if hasattr(self.app, 'selected_poll_id'):
            self.load_results(self.app.selected_poll_id)
            
    def handle_fast_update(self, source: str, data: Any, current_poll_id: int):
        # Only update if the data is about the current poll
        if source in ["vote_on_poll", "edit_poll", "poll_status"]:
            poll = data
            if poll["id"] == current_poll_id:
                # We have the full poll data, we can just display it!
                self.display_data(poll)
        elif source == "delete_poll":
            if data == current_poll_id:
                messagebox.showinfo("Poll Deleted", "This poll has been deleted by its creator.")
                self.go_back()
    
    def load_results(self, poll_id):
        # Show loading message
        for widget in self.results_container.winfo_children():
            widget.destroy()
        loading_label = ctk.CTkLabel(
            self.results_container,
            text="Loading results...",
            font=("Helvetica", 14),
            text_color="#AAAAAA"
        )
        loading_label.pack(pady=20)
            
        def do_request():
            return self.app.socket_client.send_request({
                "type": "get_poll_results",
                "poll_id": poll_id
            })
            
        def on_done(response):
            if response.get("success"):
                data = response["results"]
                self.display_data(data)
            else:
                for widget in self.results_container.winfo_children():
                    widget.destroy()
                error_label = ctk.CTkLabel(
                    self.results_container,
                    text="Failed to load results",
                    font=("Helvetica", 14),
                    text_color="#ff4444"
                )
                error_label.pack(pady=20)
                
        self.app.run_in_background(do_request, on_done)

    def display_data(self, data):
        # Clear previous results
        for widget in self.results_container.winfo_children():
            widget.destroy()
            
        poll_id = data["id"]
        self.question_label.configure(text=data["question"])
        
        # Normalize data (handle both raw poll and calculated results formats)
        votes = data["votes"]
        if "total_votes" in data:
            total_votes = data["total_votes"]
            # data_dict format is assumed to be {"count": X, "voters": [...]}
            processed_votes = votes 
        else:
            # Raw poll format: votes = {"option": ["voter1", "voter2"]}
            total_votes = sum(len(v) for v in votes.values())
            processed_votes = {k: {"count": len(v), "voters": v} for k, v in votes.items()}
            
        status = data.get("status", "OPEN")
        
        self.check_user_vote(poll_id)
        
        # Status Indicator
        status_color = "#4CAF50" if status == "OPEN" else "#f44336"
        status_label = ctk.CTkLabel(
            self.results_container,
            text=f"Poll Status: {status}",
            font=("Helvetica", 14, "bold"),
            text_color=status_color
        )
        status_label.pack(pady=(0, 10))

        # Display results in cards - like poll cards
        for option in data["options"]:
            data_dict = processed_votes.get(option, {"count": 0, "voters": []})
            count = data_dict["count"]
            voters_list = data_dict.get("voters", [])
            
            if total_votes > 0:
                percentage = (count / total_votes) * 100
            else:
                percentage = 0
            
            # Result Card - same style as poll cards
            result_card = ctk.CTkFrame(self.results_container, fg_color="#2b2b2b", corner_radius=10)
            result_card.pack(fill="x", pady=5)
                
            # Option info row
            info_frame = ctk.CTkFrame(result_card, fg_color="transparent")
            info_frame.pack(fill="x", padx=15, pady=(15, 5))
            
            ctk.CTkLabel(
                info_frame,
                text=option,
                font=("Helvetica", 16, "bold"),
                text_color="#ffffff"
            ).pack(side="left")
            
            ctk.CTkLabel(
                info_frame,
                text=f"{count} votes ({percentage:.1f}%)",
                font=("Helvetica", 14),
                text_color="#888888"
            ).pack(side="right")
            
            # Progress bar
            progress_frame = ctk.CTkFrame(result_card, fg_color="transparent")
            progress_frame.pack(fill="x", padx=15, pady=5)
            
            progress = ctk.CTkProgressBar(progress_frame, height=15, corner_radius=10)
            progress.set(percentage / 100)
            progress.pack(fill="x")
            
            # Winner gets green, others get blue
            if total_votes > 0:
                max_count = max([v["count"] for v in processed_votes.values()], default=0)
                color = "#4CAF50" if count == max_count and count > 0 else "#2196F3"
            else:
                color = "#2196F3"
            
            progress.configure(progress_color=color)
            
            # Voters list
            if voters_list:
                voters_text = ", ".join(voters_list)
                ctk.CTkLabel(
                    result_card,
                    text=f"Voters: {voters_text}",
                    font=("Helvetica", 12),
                    text_color="#666666",
                    anchor="w"
                ).pack(fill="x", padx=15, pady=(5, 15))
    
    def check_user_vote(self, poll_id):
        """Check what the user voted for in this poll"""
        history_response = self.app.socket_client.send_request({
            "type": "get_history",
            "username": self.app.current_user
        })
        
        if history_response.get("success"):
            history = history_response.get("history", [])
            for entry in history:
                if entry.get("poll_id") == poll_id:
                    vote = entry.get('option') or entry.get('candidate', 'N/A')
                    self.user_vote_label.configure(
                        text=f"Your vote: {vote}"
                    )
                    return
        
        self.user_vote_label.configure(text="")
    
    def go_back(self):
        self.app.go_back()
