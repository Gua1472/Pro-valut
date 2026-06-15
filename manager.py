# code of manager.py
import os
import base64
import hmac
import hashlib
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

def generate_dual_keys(password: str, salt: bytes):
    """Ek password se do alag keys generate karta hai: Encryption aur HMAC ke liye"""
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=64, # 32 bytes for AES, 32 bytes for HMAC
        salt=salt,
        iterations=100000,
        backend=default_backend()
    )
    key_material = kdf.derive(password.encode())
    return key_material[:32], key_material[32:]

# Text logic ke liye helper (Purani compatibility ke liye)
def encrypt_data(data: bytes, password: str = None) -> bytes:
    try:
        if password:
            salt = os.urandom(16)
            nonce = os.urandom(16)
            enc_key, hmac_key = generate_dual_keys(password, salt)
            cipher = Cipher(algorithms.AES(enc_key), modes.CTR(nonce), backend=default_backend())
            encryptor = cipher.encryptor()
            ct = encryptor.update(data) + encryptor.finalize()
            # HMAC calculation
            sig = hmac.new(hmac_key, salt + nonce + ct, hashlib.sha256).digest()
            return b"[LOCKED-VAULT]" + base64.b64encode(salt + nonce + sig + ct)
        return b"[SIMPLE-VAULT]" + base64.b64encode(data)
    except: return None

def decrypt_data(data: bytes, password: str = None) -> bytes:
    try:
        if data.startswith(b"[LOCKED-VAULT]"):
            raw = base64.b64decode(data.replace(b"[LOCKED-VAULT]", b""))
            salt, nonce, sig, ct = raw[:16], raw[16:32], raw[32:64], raw[64:]
            enc_key, hmac_key = generate_dual_keys(password, salt)
            # Verify Integrity first
            expected_sig = hmac.new(hmac_key, salt + nonce + ct, hashlib.sha256).digest()
            if not hmac.compare_digest(sig, expected_sig): return None
            
            cipher = Cipher(algorithms.AES(enc_key), modes.CTR(nonce), backend=default_backend())
            decryptor = cipher.decryptor()
            return decryptor.update(ct) + decryptor.finalize()
        elif data.startswith(b"[SIMPLE-VAULT]"):
            return base64.b64decode(data.replace(b"[SIMPLE-VAULT]", b""))
    except: return None