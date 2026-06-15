import customtkinter as ctk

class AppStructure:
    def setup_ui(self):
        # Grid Configuration
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # 1. Sidebar Design
        self.sidebar = ctk.CTkFrame(self, width=200, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        
        ctk.CTkLabel(self.sidebar, text="PRO VAULT", font=ctk.CTkFont(size=22, weight="bold")).pack(pady=30)
        
        self.btn_locker_nav = ctk.CTkButton(self.sidebar, text="File Locker", command=self.show_locker)
        self.btn_locker_nav.pack(pady=10, padx=20)
        
        self.btn_text_nav = ctk.CTkButton(self.sidebar, text="Text Encryptor", command=self.show_text_tool)
        self.btn_text_nav.pack(pady=10, padx=20)

        # 2. Main Container Frames
        self.locker_frame = ctk.CTkFrame(self, corner_radius=15, fg_color="transparent")
        self.text_frame = ctk.CTkFrame(self, corner_radius=15, fg_color="transparent")

        self.create_locker_widgets()
        self.create_text_widgets()

    def create_locker_widgets(self):
        ctk.CTkLabel(self.locker_frame, text="File & Folder Protection", font=ctk.CTkFont(size=24, weight="bold")).pack(pady=15)
        
        self.path_box = ctk.CTkLabel(self.locker_frame, text="No Selection", fg_color="#2b2b2b", height=45, width=550, corner_radius=10, text_color="#3498db")
        self.path_box.pack(pady=5)
        
        self.btn_browse = ctk.CTkButton(self.locker_frame, text="Select Target ▾", command=self.show_dropdown_menu, width=200)
        self.btn_browse.pack(pady=5)

        self.file_mode = ctk.StringVar(value="Password")
        f_mode_frame = ctk.CTkFrame(self.locker_frame, fg_color="transparent")
        f_mode_frame.pack(pady=5)
        
        ctk.CTkRadioButton(f_mode_frame, text="Password Mode", variable=self.file_mode, value="Password", command=self.toggle_file_pass).grid(row=0, column=0, padx=20)
        ctk.CTkRadioButton(f_mode_frame, text="Simple Mode", variable=self.file_mode, value="Simple", command=self.toggle_file_pass).grid(row=0, column=1, padx=20)

        self.file_pass = ctk.CTkEntry(self.locker_frame, placeholder_text="Master Key...", show="*", width=350, height=35)
        self.file_pass.pack(pady=5)

        # --- PROGRESS BAR WIDGETS ---
        self.progress_label = ctk.CTkLabel(self.locker_frame, text="Ready", font=ctk.CTkFont(size=12))
        self.progress_label.pack(pady=(10, 2))
        self.progress_bar = ctk.CTkProgressBar(self.locker_frame, width=400)
        self.progress_bar.set(0)
        self.progress_bar.pack(pady=2)

        self.f_btn_row = ctk.CTkFrame(self.locker_frame, fg_color="transparent")
        self.f_btn_row.pack(pady=15)
        
        self.btn_enc = ctk.CTkButton(self.f_btn_row, text="ENCRYPT", fg_color="#922b21", width=160, height=40, command=lambda: self.run_task(True))
        self.btn_enc.grid(row=0, column=0, padx=15)
        
        self.btn_dec = ctk.CTkButton(self.f_btn_row, text="DECRYPT", fg_color="#1e8449", width=160, height=40, command=lambda: self.run_task(False))
        self.btn_dec.grid(row=0, column=1, padx=15)

        # --- FIX: PERFECTLY CENTERED Activity Logs / History HEADING ---
        self.history_title = ctk.CTkLabel(
            self.locker_frame, 
            text="Activity Logs", 
            font=ctk.CTkFont(size=14, weight="bold"),
            justify="center",
            anchor="center"
        )
        self.history_title.pack(pady=(15, 5), anchor="center")
        
        # --- SCROLLABLE LOGS FRAME ---
        self.log_container = ctk.CTkScrollableFrame(self.locker_frame, height=130, width=560, fg_color="#1c1c1c")
        self.log_container.pack(pady=5, anchor="center")
        self.log_items = [] # Stores list of active log row widgets

    def create_text_widgets(self):
        ctk.CTkLabel(self.text_frame, text="Secure Text Vault", font=ctk.CTkFont(size=24, weight="bold")).pack(pady=20)
        
        self.text_box = ctk.CTkTextbox(self.text_frame, height=200, width=580, font=("Consolas", 14))
        self.text_box.pack(pady=10)
        
        self.txt_mode = ctk.StringVar(value="Password")
        t_mode_frame = ctk.CTkFrame(self.text_frame, fg_color="transparent")
        t_mode_frame.pack(pady=5)
        
        ctk.CTkRadioButton(t_mode_frame, text="Secure Mode", variable=self.txt_mode, value="Password", command=self.toggle_text_pass).grid(row=0, column=0, padx=20)
        ctk.CTkRadioButton(t_mode_frame, text="Normal Mode", variable=self.txt_mode, value="Simple", command=self.toggle_text_pass).grid(row=0, column=1, padx=20)
        
        self.text_pass = ctk.CTkEntry(self.text_frame, placeholder_text="Password...", show="*", width=350, height=40)
        self.text_pass.pack(pady=10)

        self.t_btn_row = ctk.CTkFrame(self.text_frame, fg_color="transparent")
        self.t_btn_row.pack(pady=20)
        
        self.btn_txt_enc = ctk.CTkButton(self.t_btn_row, text="ENCRYPT TEXT", command=self.handle_txt_enc)
        self.btn_txt_enc.grid(row=0, column=0, padx=10)
        
        self.btn_txt_dec = ctk.CTkButton(self.t_btn_row, text="DECRYPT TEXT", command=self.handle_txt_dec)
        self.btn_txt_dec.grid(row=0, column=1, padx=10)
        
        self.save_btn = ctk.CTkButton(self.text_frame, text="EXPORT FILE ▾", fg_color="#d35400", command=self.show_save_menu)
        self.save_btn.pack(pady=10)