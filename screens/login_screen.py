import customtkinter as ctk


class LoginScreen(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        
        self.role_var = ctk.StringVar(value="User")
        
        self.configure(fg_color="#1a1a1a")
        
        # Main Card - Polished without border
        content_frame = ctk.CTkFrame(
            self, 
            fg_color="#2b2b2b", 
            corner_radius=20
        )
        content_frame.place(relx=0.5, rely=0.5, anchor="center")
        
        # 1. Voting System (Title)
        title_label = ctk.CTkLabel(
            content_frame,
            text="Voting System",
            font=("Helvetica", 36, "bold"),
            text_color="#4CAF50"
        )
        title_label.pack(pady=(40, 30), padx=60)
        
        # 2. Username
        self.username_entry = ctk.CTkEntry(
            content_frame,
            placeholder_text="Username",
            width=320,
            height=50,
            font=("Helvetica", 15),
            corner_radius=10
        )
        self.username_entry.pack(pady=10, padx=60)
        
        # 3. Password
        self.password_entry = ctk.CTkEntry(
            content_frame,
            placeholder_text="Password",
            show="*",
            width=320,
            height=50,
            font=("Helvetica", 15),
            corner_radius=10
        )
        self.password_entry.pack(pady=10, padx=60)
        
        # 4. User/Admin (Role)
        role_label = ctk.CTkLabel(
            content_frame,
            text="Login as:",
            font=("Helvetica", 13),
            text_color="#888888"
        )
        role_label.pack(pady=(5, 2))
        
        self.role_tabs = ctk.CTkSegmentedButton(
            content_frame,
            values=["User", "Admin"],
            command=self.toggle_role,
            variable=self.role_var,
            width=320,
            height=40,
            font=("Helvetica", 14),
            corner_radius=10,
            selected_color="#4CAF50",
            selected_hover_color="#45a049"
        )
        self.role_tabs.pack(pady=(0, 5), padx=60)
        self.role_tabs.set("User")

        # 6. Message Label (Feedback)
        self.message_label = ctk.CTkLabel(
            content_frame,
            text="",
            font=("Helvetica", 12),
            text_color="#ff4444"
        )
        self.message_label.pack(pady=2)
        
        # 5. Login/Create Account (Actions)
        button_frame = ctk.CTkFrame(content_frame, fg_color="transparent")
        button_frame.pack(pady=(5, 50), padx=60)
        
        login_btn = ctk.CTkButton(
            button_frame,
            text="Login",
            command=self.login,
            width=155,
            height=50,
            font=("Helvetica", 15, "bold"),
            fg_color="#4CAF50",
            hover_color="#45a049",
            corner_radius=10
        )
        login_btn.pack(side="left", padx=5)
        
        register_btn = ctk.CTkButton(
            button_frame,
            text="Create Account",
            command=self.register,
            width=155,
            height=50,
            font=("Helvetica", 15, "bold"),
            fg_color="#2196F3",
            hover_color="#1976D2",
            corner_radius=10
        )
        register_btn.pack(side="left", padx=5)
        
        self.username_entry.bind("<Return>", lambda e: self.password_entry.focus())
        self.password_entry.bind("<Return>", lambda e: self.login())
    
    def toggle_role(self, value):
        # Update UI text/state if needed
        pass

    def login(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()
        selected_role = self.role_var.get() # "Voter" or "Admin"
        
        if not username or not password:
            self.show_message("Please fill in all fields", error=True)
            return
        
        # Pre-check for strict Admin requirement
        if selected_role == "Admin" and username != "admin":
             self.show_message("Only 'admin' can login as Admin", error=True)
             return

        self.show_message("Authenticating...", error=False)
        
        def do_request():
            return self.app.socket_client.send_request({
                "type": "login",
                "username": username,
                "password": password
            })
            
        def on_done(response):
            if response.get("success"):
                server_role = response.get("role", "USER")
                
                if selected_role == "Admin" and server_role != "ADMIN":
                    self.show_message("Access Denied: Not an Admin account", error=True)
                    return
                
                if selected_role == "User" and server_role == "ADMIN":
                     self.show_message("Please log in as Admin", error=True)
                     return
                
                self.app.current_user = username
                self.app.user_role = server_role
                self.show_message("Login successful!", error=False)
                self.clear_fields()
                
                if self.app.user_role == "ADMIN":
                    self.app.show_screen("admin_dashboard")
                else:
                    self.app.show_screen("choice")
            else:
                self.show_message(response.get("message", "Login failed"), error=True)
                
        self.app.run_in_background(do_request, on_done)
    
    def register(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()
        role = self.role_var.get() # Get selected role ("User" or "Admin")
        
        if not username or not password:
            self.show_message("Please fill in all fields", error=True)
            return
            
        self.show_message("Creating account...", error=False)
        
        def do_request():
            return self.app.socket_client.send_request({
                "type": "register",
                "username": username,
                "password": password,
                "role": role # Send the role to the server
            })
            
        def on_done(response):
            if response.get("success"):
                self.app.current_user = username
                # Update user role for the app session
                server_role = "ADMIN" if role == "Admin" else "USER"
                self.app.user_role = server_role
                
                self.show_message("Account created!", error=False)
                self.clear_fields()
                
                if self.app.user_role == "ADMIN":
                    self.app.show_screen("admin_dashboard")
                else:
                    self.app.show_screen("choice")
            else:
                self.show_message(response.get("message", "Registration failed"), error=True)
                
        self.app.run_in_background(do_request, on_done)
    
    def show_message(self, message: str, error: bool = True):
        self.message_label.configure(
            text=message,
            text_color="#ff4444" if error else "#4CAF50"
        )
    
    def clear_fields(self):
        self.username_entry.delete(0, "end")
        self.password_entry.delete(0, "end")
        self.message_label.configure(text="")
