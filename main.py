# code of main.py 
import customtkinter as ctk
from structure import AppStructure
import text_logic
import file_logic
import hashlib
import json
import os

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

CONFIG_FILE = "config.json"

class ModernLockerApp(ctk.CTk, AppStructure):
    def __init__(self):
        super().__init__()
        self.title("PRO VAULT - Secure Access")
        self.geometry("950x650")
        self.current_path = ""
        
        # Center the window on screen
        self.after(0, lambda: self.wm_state('normal'))
        
        self.show_login_screen()

    def show_login_screen(self):
        # --- Main Background Styling ---
        self.login_bg = ctk.CTkFrame(self, fg_color="#1a1a1a") # Darker background
        self.login_bg.place(relx=0, rely=0, relwidth=1, relheight=1)

        # --- Professional Login Card ---
        self.login_frame = ctk.CTkFrame(
            self.login_bg, 
            width=400, 
            height=450, 
            corner_radius=20,
            border_width=2,
            border_color="#3b3b3b",
            fg_color="#242424" # Slightly lighter than BG
        )
        self.login_frame.place(relx=0.5, rely=0.5, anchor="center")

        # --- Icon/Logo Placeholder ---
        self.brand_label = ctk.CTkLabel(
            self.login_frame, 
            text="🔒", 
            font=ctk.CTkFont(size=50)
        )
        self.brand_label.pack(pady=(30, 0))

        self.title_label = ctk.CTkLabel(
            self.login_frame, 
            text="PRO VAULT", 
            font=ctk.CTkFont(size=28, weight="bold", family="Inter")
        )
        self.title_label.pack(pady=(5, 20))

        # --- Dynamic Info Text ---
        is_first_run = not os.path.exists(CONFIG_FILE)
        msg = "Setup Master Key" if is_first_run else "Welcome Back!"
        sub_msg = "Create a new password to secure your files" if is_first_run else "Enter password to decrypt your vault"
        btn_txt = "INITIALIZE" if is_first_run else "UNLOCK ACCESS"

        self.lbl_info = ctk.CTkLabel(
            self.login_frame, 
            text=msg, 
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color="#3498db"
        )
        self.lbl_info.pack(pady=(10, 0))

        self.lbl_sub = ctk.CTkLabel(
            self.login_frame, 
            text=sub_msg, 
            font=ctk.CTkFont(size=12),
            text_color="gray"
        )
        self.lbl_sub.pack(pady=(0, 20))

        # --- Input Field ---
        self.entry_pass = ctk.CTkEntry(
            self.login_frame, 
            placeholder_text="Enter Master Password", 
            show="*", 
            width=300, 
            height=45,
            border_color="#3b3b3b",
            fg_color="#1a1a1a",
            justify="center"
        )
        self.entry_pass.pack(pady=10)
        self.entry_pass.bind("<Return>", lambda event: self.handle_login()) # Enter key support

        # --- Login Button with Hover Effect ---
        self.btn_login = ctk.CTkButton(
            self.login_frame, 
            text=btn_txt, 
            command=self.handle_login,
            width=300,
            height=45,
            corner_radius=10,
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color="#1f538d",
            hover_color="#1a4575"
        )
        self.btn_login.pack(pady=(20, 30))

    def handle_login(self):
        entered_pass = self.entry_pass.get().strip()
        if not entered_pass:
            self.lbl_info.configure(text="⚠️ Field Empty", text_color="#e74c3c")
            return

        hashed_pass = hashlib.sha256(entered_pass.encode()).hexdigest()

        if not os.path.exists(CONFIG_FILE):
            with open(CONFIG_FILE, "w") as f:
                json.dump({"master_key": hashed_pass}, f)
            self.start_main_app()
        else:
            with open(CONFIG_FILE, "r") as f:
                try:
                    data = json.load(f)
                    if data["master_key"] == hashed_pass:
                        self.start_main_app()
                    else:
                        self.lbl_info.configure(text="❌ Access Denied", text_color="#e74c3c")
                        self.entry_pass.delete(0, 'end')
                except:
                    os.remove(CONFIG_FILE)
                    self.lbl_info.configure(text="Config Corrupted. Restarting...")

    def start_main_app(self):
        # Cleanup Login UI
        self.login_bg.destroy()
        # Start Main Logic
        self.setup_ui() 
        self.show_locker() 
        text_logic.load_history(self)

    # --- (Navigation Functions same as before) ---
    def show_locker(self):
        self.text_frame.grid_forget()
        self.locker_frame.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)
    def show_text_tool(self):
        self.locker_frame.grid_forget()
        self.text_frame.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)
    def toggle_file_pass(self):
        if self.file_mode.get() == "Simple": self.file_pass.pack_forget()
        else: self.file_pass.pack(pady=10, before=self.f_btn_row)
    def toggle_text_pass(self):
        if self.txt_mode.get() == "Simple": self.text_pass.pack_forget()
        else: self.text_pass.pack(pady=10, before=self.t_btn_row)
    def show_dropdown_menu(self): file_logic.show_dropdown_menu(self)
    def show_save_menu(self): file_logic.show_save_menu(self)
    def handle_txt_enc(self): text_logic.handle_txt_encode(self.text_box, self.text_pass, self.txt_mode)
    def handle_txt_dec(self): text_logic.handle_txt_decode(self.text_box, self.text_pass, self.txt_mode)
    def run_task(self, enc): file_logic.run_file_task(self, enc)

if __name__ == "__main__":
    app = ModernLockerApp()
    app.mainloop()