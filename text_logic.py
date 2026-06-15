# code of text_logic.py
import os
import datetime
import json
import customtkinter as ctk
from tkinter import filedialog, messagebox
from fpdf import FPDF
import manager

HISTORY_FILE = "history_log.json"

# =====================================================================
# 1. LIVE HISTORY LOGGING MANAGEMENT
# =====================================================================
def save_log_to_file(log_entry):
    """History ko JSON file mein save karta hai"""
    logs = []
    if os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, "r") as f:
            try: logs = json.load(f)
            except: logs = []
    
    logs.append(log_entry)
    # Sirf aakhri 50 logs rakhte hain taake file boht bari na ho jaye
    if len(logs) > 50: logs = logs[-50:]
    
    with open(HISTORY_FILE, "w") as f:
        json.dump(logs, f, indent=4)

def load_history(app_instance):
    """App start hote hi purani history load karta hai"""
    if os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, "r") as f:
            try:
                logs = json.load(f)
                for log in logs:
                    _render_log_row(app_instance, log['time'], log['msg'])
            except: pass

def add_log(app_instance, clean_message):
    """Naya log generate karke save aur display karta hai"""
    timestamp = datetime.datetime.now().strftime("%H:%M:%S")
    save_log_to_file({"time": timestamp, "msg": clean_message})
    _render_log_row(app_instance, timestamp, clean_message)

def _render_log_row(app_instance, time, msg):
    """UI mein log row banane ka kaam"""
    row_frame = ctk.CTkFrame(app_instance.log_container, fg_color="transparent")
    row_frame.pack(fill="x", pady=2, padx=5)
    
    lbl = ctk.CTkLabel(row_frame, text=f"[{time}] {msg}", font=("Consolas", 11), text_color="#2ecc71", anchor="w")
    lbl.pack(side="left", fill="x", expand=True)
    
    btn_del = ctk.CTkButton(row_frame, text="❌", width=25, height=18, fg_color="transparent", 
                             hover_color="#922b21", text_color="#e74c3c",
                             command=lambda rf=row_frame: rf.destroy())
    btn_del.pack(side="right", padx=5)

# =====================================================================
# 2. TEXT ENGINE LOGIC
# =====================================================================
def handle_txt_encode(text_box, text_pass, txt_mode):
    raw_content = text_box.get("1.0", "end-1c").strip()
    pwd = text_pass.get().strip()
    is_simple = (txt_mode.get() == "Simple")
    
    if not raw_content:
        messagebox.showwarning("Warning", "Text box is empty!")
        return
    if raw_content.startswith("[LOCKED-VAULT]") or raw_content.startswith("[SIMPLE-VAULT]"):
        messagebox.showerror("Error", "Text is already encrypted!")
        return
    if not is_simple and not pwd:
        messagebox.showerror("Error", "Password is required for Secure Mode!")
        return
        
    res = manager.encrypt_data(raw_content.encode('utf-8'), None if is_simple else pwd)
    if res:
        text_box.delete("1.0", "end")
        text_box.insert("1.0", res.decode('utf-8'))
        text_pass.delete(0, 'end')
        # Ham app_instance ka access nahi rakhte yahan, isliye add_log call nahi ho raha
        # Ye main.py handle karega
    else:
        messagebox.showerror("Error", "Encryption Failed!")

def handle_txt_decode(text_box, text_pass, txt_mode):
    """ERROR FIX: Ye function missing tha"""
    raw_content = text_box.get("1.0", "end-1c").strip()
    pwd = text_pass.get().strip()
    is_simple = (txt_mode.get() == "Simple")
    
    if not raw_content:
        messagebox.showwarning("Warning", "Text box is empty!")
        return
    if not (raw_content.startswith("[LOCKED-VAULT]") or raw_content.startswith("[SIMPLE-VAULT]")):
        messagebox.showerror("Error", "Text is not encrypted!")
        return
    if raw_content.startswith("[LOCKED-VAULT]") and is_simple:
        messagebox.showerror("Error", "This text is password protected. Use Secure Mode!")
        return
    if not is_simple and not pwd:
        messagebox.showerror("Error", "Please enter the password!")
        return
        
    res = manager.decrypt_data(raw_content.encode('utf-8'), pwd if pwd else None)
    if res:
        text_box.delete("1.0", "end")
        text_box.insert("1.0", res.decode('utf-8'))
        text_pass.delete(0, 'end')
    else:
        messagebox.showerror("Error", "Decryption Failed! Wrong password.")

# =====================================================================
# 3. EXPORTING LOGIC
# =====================================================================
def handle_save_file(text_box, file_type):
    content = text_box.get("1.0", "end-1c")
    if not content.strip():
        messagebox.showwarning("Warning", "Nothing to export!")
        return
    p = filedialog.asksaveasfilename(defaultextension=f".{file_type}", 
                                     filetypes=[(f"{file_type.upper()} Files", f"*.{file_type}")])
    if p:
        if file_type == "pdf":
            try:
                pdf = FPDF()
                pdf.add_page()
                pdf.set_font("Arial", size=12)
                # Clean content for PDF
                clean_txt = content.encode('latin-1', 'replace').decode('latin-1')
                pdf.multi_cell(0, 10, txt=clean_txt)
                pdf.output(p)
                messagebox.showinfo("Saved", "PDF successfully exported!")
            except Exception as e:
                messagebox.showerror("Error", f"PDF Export Failed: {e}")
        else:
            with open(p, "w", encoding="utf-8") as f:
                f.write(content)
            messagebox.showinfo("Saved", "File successfully exported!")