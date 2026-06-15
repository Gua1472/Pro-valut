# code of processor.py
import os
import hmac
import hashlib
import manager
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

CHUNK_SIZE = 64 * 1024  # 64KB Chunks for RAM efficiency

def process_single_file(file_path: str, password: str, is_simple: bool, enc_mode: bool) -> bool:
    temp_p = file_path + ".tmp"
    try:
        if enc_mode:
            # --- ENCRYPTION LOGIC ---
            if file_path.endswith(".locked"): return False
            
            salt = os.urandom(16)
            nonce = os.urandom(16)
            
            with open(file_path, "rb") as f_in, open(temp_p, "wb") as f_out:
                if not is_simple:
                    # Password Mode
                    f_out.write(b"HMC") # Header
                    f_out.write(salt + nonce)
                    
                    enc_key, hmac_key = manager.generate_dual_keys(password, salt)
                    cipher = Cipher(algorithms.AES(enc_key), modes.CTR(nonce), backend=default_backend())
                    encryptor = cipher.encryptor()
                    h = hmac.new(hmac_key, b"", hashlib.sha256)
                    
                    while True:
                        chunk = f_in.read(CHUNK_SIZE)
                        if not chunk: break
                        ct_chunk = encryptor.update(chunk)
                        f_out.write(ct_chunk)
                        h.update(ct_chunk) # HMAC only on ciphertext
                    
                    f_out.write(encryptor.finalize())
                    f_out.write(h.digest()) # Append 32-byte signature at the end
                else:
                    # Simple Mode
                    f_out.write(b"SMP")
                    while True:
                        chunk = f_in.read(CHUNK_SIZE)
                        if not chunk: break
                        f_out.write(chunk)

            os.replace(temp_p, file_path + ".locked")
            os.remove(file_path)
            return True

        else:
            # --- DECRYPTION LOGIC ---
            if not file_path.endswith(".locked"): return False
            
            file_size = os.path.getsize(file_path)
            
            with open(file_path, "rb") as f_in:
                header = f_in.read(3)
                
                if header == b"HMC":
                    salt = f_in.read(16)
                    nonce = f_in.read(16)
                    
                    # Calculate how much encrypted data is there (Total - Header - Salt - Nonce - HMAC)
                    data_to_read = file_size - (3 + 16 + 16 + 32)
                    
                    enc_key, hmac_key = manager.generate_dual_keys(password, salt)
                    cipher = Cipher(algorithms.AES(enc_key), modes.CTR(nonce), backend=default_backend())
                    decryptor = cipher.decryptor()
                    h = hmac.new(hmac_key, b"", hashlib.sha256)
                    
                    with open(temp_p, "wb") as f_out:
                        read_so_far = 0
                        while read_so_far < data_to_read:
                            to_read = min(CHUNK_SIZE, data_to_read - read_so_far)
                            chunk = f_in.read(to_read)
                            if not chunk: break
                            h.update(chunk)
                            f_out.write(decryptor.update(chunk))
                            read_so_far += len(chunk)
                        f_out.write(decryptor.finalize())
                    
                    # Verify HMAC
                    stored_sig = f_in.read(32)
                    if not hmac.compare_digest(h.digest(), stored_sig):
                        os.remove(temp_p)
                        return False # Password Galat hai ya file corrupt hai
                        
                elif header == b"SMP":
                    with open(temp_p, "wb") as f_out:
                        while True:
                            chunk = f_in.read(CHUNK_SIZE)
                            if not chunk: break
                            f_out.write(chunk)
                else:
                    return False

            # Replace original with decrypted
            new_name = file_path.replace(".locked", "")
            if os.path.exists(new_name): os.remove(new_name)
            os.replace(temp_p, new_name)
            return True

    except Exception as e:
        print(f"Processor Error: {e}")
        if os.path.exists(temp_p): os.remove(temp_p)
        return False

def bulk_process_files(target_path: str, password: str, is_simple: bool, encrypt_mode: bool, progress_callback=None):
    files_to_process = []
    if os.path.isfile(target_path):
        files_to_process.append(target_path)
    elif os.path.isdir(target_path):
        for root, _, files in os.walk(target_path):
            for file in files:
                if file.lower() in ["desktop.ini", "thumbs.db", ".ds_store"]: continue
                f_path = os.path.join(root, file)
                if encrypt_mode and not file.endswith(".locked"): files_to_process.append(f_path)
                elif not encrypt_mode and file.endswith(".locked"): files_to_process.append(f_path)

    if not files_to_process: return "empty_target"

    success_count = 0
    total = len(files_to_process)
    
    for idx, f_path in enumerate(files_to_process, 1):
        if process_single_file(f_path, password, is_simple, encrypt_mode):
            success_count += 1
        if progress_callback:
            progress_callback(idx, total)

    return success_count if success_count > 0 else False