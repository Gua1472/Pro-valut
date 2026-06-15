import os
import threading
from tkinter import filedialog, messagebox, Menu
import processor
import text_logic  # Core log management functionality ke liye

# =====================================================================
# 1. UI SELECTORS & DROPDOWNS
# =====================================================================
def show_dropdown_menu(app_instance):
    m = Menu(app_instance, tearoff=0)
    m.add_command(label="Select File", command=lambda: pick_f(app_instance))
    m.add_command(label="Select Folder", command=lambda: pick_d(app_instance))
    m.tk_popup(app_instance.btn_browse.winfo_rootx(), app_instance.btn_browse.winfo_rooty() + app_instance.btn_browse.winfo_height())

def pick_f(app_instance):
    p = filedialog.askopenfilename()
    if p: 
        app_instance.current_path = p
        app_instance.path_box.configure(text=f"File: {os.path.basename(p)}", text_color="#2ecc71")

def pick_d(app_instance):
    p = filedialog.askdirectory()
    if p: 
        app_instance.current_path = p
        app_instance.path_box.configure(text=f"Folder: {os.path.basename(p)}", text_color="#f1c40f")

def show_save_menu(app_instance):
    menu = Menu(app_instance, tearoff=0)
    menu.add_command(label="Save as PDF", command=lambda: text_logic.handle_save_file(app_instance.text_box, "pdf"))
    menu.add_command(label="Save as Text", command=lambda: text_logic.handle_save_file(app_instance.text_box, "txt"))
    menu.tk_popup(app_instance.save_btn.winfo_rootx(), app_instance.save_btn.winfo_rooty() + app_instance.save_btn.winfo_height())

# =====================================================================
# 2. FILES THREADING & PROCESSING ENGINE
# =====================================================================
def run_file_task(app_instance, enc):
    target = app_instance.current_path
    if not target:
        messagebox.showwarning("Warning", "Please select a target first!")
        return

    pwd = app_instance.file_pass.get().strip()
    is_simple = (app_instance.file_mode.get() == "Simple")

    if not enc:
        if os.path.isfile(target):
            if not target.endswith(".locked"):
                messagebox.showerror("Error", "This file is not encrypted! Cannot decrypt.")
                return
        elif os.path.isdir(target):
            has_locked_file = False
            for root, _, files in os.walk(target):
                for file in files:
                    if file.endswith(".locked"):
                        has_locked_file = True
                        break
            if not has_locked_file:
                messagebox.showerror("Error", "This folder does not contain any encrypted (.locked) files!")
                return
    else:
        if os.path.isfile(target):
            if target.endswith(".locked"):
                messagebox.showinfo("Notice", "This file is already encrypted!")
                return

    if not is_simple and not pwd:
        messagebox.showerror("Error", "Password is required for Password Mode!")
        return

    app_instance.btn_enc.configure(state="disabled")
    app_instance.btn_dec.configure(state="disabled")
    app_instance.progress_bar.set(0)

    def progress_callback(current, total):
        pct = current / total
        app_instance.after(0, lambda: app_instance.progress_bar.set(pct))
        app_instance.after(0, lambda: app_instance.progress_label.configure(text=f"Processed: {current}/{total} items"))

    t = threading.Thread(target=_bg_worker, args=(app_instance, target, pwd, is_simple, enc, progress_callback))
    t.daemon = True
    t.start()

def _bg_worker(app_instance, target, pwd, is_simple, enc, progress_callback):
    count = processor.bulk_process_files(target, pwd, is_simple, enc, progress_callback)
    app_instance.after(0, lambda: _post_execute_ui(app_instance, count, enc, target))

def _post_execute_ui(app_instance, count, enc, target):
    app_instance.btn_enc.configure(state="normal")
    app_instance.btn_dec.configure(state="normal")
    name = os.path.basename(target)
    
    if isinstance(count, int) and count > 0:
        status = "encrypted" if enc else "decrypted"
        text_logic.add_log(app_instance, f"file {name} .... {status}")
        
        messagebox.showinfo("Done", f"Successfully processed {count} items.")
        app_instance.current_path = ""
        app_instance.path_box.configure(text="No Selection", text_color="#3498db")
        app_instance.file_pass.delete(0, 'end')
        app_instance.progress_label.configure(text="Ready")
        app_instance.progress_bar.set(0)
    else:
        status = "encryption failed" if enc else "decryption failed"
        text_logic.add_log(app_instance, f"file {name} .... {status}")
        app_instance.progress_label.configure(text="Operation Failed")
        if enc:
            messagebox.showerror("Failed", "Encryption process failed!")
        else:
            messagebox.showerror("Failed", "Decryption failed! Incorrect password.")