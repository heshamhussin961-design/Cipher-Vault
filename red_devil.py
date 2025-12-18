import os
import struct
import hashlib
import time
import sys
import secrets
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives import padding
from cryptography.hazmat.backends import default_backend

# --- Red Devil Colors ---
RED = "\033[38;5;196m"       # أحمر فاقع
DARK_RED = "\033[38;5;88m"   # أحمر غامق
WHITE = "\033[1;37m"         # أبيض
BOLD = "\033[1m"
RESET = "\033[0m"

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def banner():
    clear_screen()
    print(RED + BOLD + r"""
   (        (                 (      (     
   )\ )     )\ )              )\ )   )\ )  
  (()/(    (()/(    (    (   (()/(  (()/(  
   /(_))    /(_))   )\   )\   /(_))  /(_)) 
  (_))     (_))_   ((_) ((_) (_))   (_))   
  | _ \     |   \  | __|\ \ / /|_ _|  | |   
  |   /     | |) | | _|  \ V /  | |   | |__ 
  |_|_\     |___/  |___|  \_/  |___|  |____| 
  """ + RESET)
    print(f"{DARK_RED}   >>> MILITARY ENCRYPTION PROTOCOL [ACTIVE] <<<{RESET}")
    print(f"{WHITE}   WARNING: IRREVERSIBLE DATA DESTRUCTION MODE.{RESET}\n")

def secure_shred(file_path):
    """تدمير الملف الأصلي بالكتابة فوقه"""
    try:
        file_size = os.path.getsize(file_path)
        print(f"{DARK_RED}[☠] TARGET IDENTIFIED FOR PURGE: {os.path.basename(file_path)}{RESET}")
        time.sleep(0.5)
        
        with open(file_path, "wb") as f:
            # Pass 1: Overwrite with random chaos
            f.write(secrets.token_bytes(file_size))
        
        os.remove(file_path)
        print(f"{RED}[✔] ORIGINAL FILE OBLITERATED.{RESET}")
    except Exception as e:
        print(f"{WHITE}[!] Shredding Error: {e}{RESET}")

def get_key(password, salt):
    """توليد مفتاح قوي من الباسورد"""
    return hashlib.pbkdf2_hmac('sha256', password.encode(), salt, 100000)

def encrypt_file(file_path, password):
    if not os.path.exists(file_path):
        print(f"{WHITE}[!] ERROR: TARGET NOT FOUND.{RESET}")
        return

    out_path = file_path + ".devil"
    salt = secrets.token_bytes(16)
    key = get_key(password, salt)
    iv = secrets.token_bytes(16)
    
    cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
    encryptor = cipher.encryptor()
    padder = padding.PKCS7(128).padder()
    
    file_size = os.path.getsize(file_path)
    processed = 0

    print(f"{RED}[*] INITIATING AES-256 LOCKDOWN...{RESET}")
    time.sleep(1)

    try:
        with open(file_path, 'rb') as f_in, open(out_path, 'wb') as f_out:
            f_out.write(salt)
            f_out.write(iv)
            
            while True:
                chunk = f_in.read(64 * 1024)
                if not chunk:
                    break
                
                f_out.write(encryptor.update(padder.update(chunk)))
                processed += len(chunk)
                
                # Progress Bar
                percent = (processed / file_size) * 100
                bar_len = 25
                filled = int(bar_len * processed // file_size)
                bar = '▓' * filled + '░' * (bar_len - filled)
                
                sys.stdout.write(f"\r{RED}[LOCKING] {bar} {int(percent)}%{RESET}")
                sys.stdout.flush()

            f_out.write(encryptor.update(padder.finalize()))
            f_out.write(encryptor.finalize())

        print(f"\n{WHITE}[+] ENCRYPTION SUCCESSFUL.{RESET}")
        secure_shred(file_path)
        
    except Exception as e:
        print(f"\n{WHITE}[!] Encryption Failed: {e}{RESET}")
        if os.path.exists(out_path): os.remove(out_path)

def decrypt_file(file_path, password):
    # التأكد من الامتداد
    if not file_path.endswith(".devil"):
        # لو المستخدم نسي يكتب الامتداد، نحاول نضيفه
        if os.path.exists(file_path + ".devil"):
             file_path = file_path + ".devil"
        else:
            print(f"{WHITE}[!] INVALID FILE TYPE (Must be .devil){RESET}")
            return

    out_path = file_path.replace(".devil", "")
    print(f"{RED}[*] ATTEMPTING TO BREAK SEAL...{RESET}")

    try:
        with open(file_path, 'rb') as f_in:
            # قراءة الملح والـ IV (أول 32 بايت)
            salt = f_in.read(16)
            iv = f_in.read(16)
            
            # التأكد من سلامة الهيدر
            if len(salt) != 16 or len(iv) != 16:
                raise ValueError("Corrupted File Header (File is too small)")

            key = get_key(password, salt)
            
            cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
            decryptor = cipher.decryptor()
            unpadder = padding.PKCS7(128).unpadder()

            with open(out_path, 'wb') as f_out:
                while True:
                    chunk = f_in.read(64 * 1024)
                    if not chunk:
                        break
                    
                    # فك التشفير أولاً
                    decrypted_chunk = decryptor.update(chunk)
                    # ثم فك الحشو (Padding)
                    f_out.write(unpadder.update(decrypted_chunk))
                
                # إنهاء العمليات بالترتيب الصحيح
                f_out.write(unpadder.update(decryptor.finalize()))
                f_out.write(unpadder.finalize())
        
        print(f"\n{RED}[+] ACCESS GRANTED. DATA RESTORED.{RESET}")
        print(f"{WHITE}[+] File Location: {out_path}{RESET}")
        
        # حذف الملف المشفر بعد النجاح فقط
        os.remove(file_path)

    except ValueError:
        # خطأ شائع عند كتابة الباسورد غلط (Padding Error)
        print(f"\n{WHITE}[!] FATAL ERROR: WRONG PASSWORD or CORRUPTED DATA.{RESET}")
        if os.path.exists(out_path): os.remove(out_path)
    except Exception as e:
        print(f"\n{WHITE}[!] SYSTEM ERROR: {e}{RESET}")
        if os.path.exists(out_path): os.remove(out_path)

if __name__ == "__main__":
    banner()
    print(f"{RED}[1] EXECUTE LOCKDOWN (Encrypt){RESET}")
    print(f"{WHITE}[2] RESTORE DATA (Decrypt){RESET}")
    
    choice = input(f"\n{DARK_RED}COMMAND >>> {RESET}")
    
    if choice == '1':
        path = input(f"{WHITE}ENTER PATH: {RESET}").strip().strip('"')
        pwd = input(f"{WHITE}ENTER PASSCODE: {RESET}")
        if path and pwd:
            encrypt_file(path, pwd)
            
    elif choice == '2':
        path = input(f"{WHITE}ENTER PATH: {RESET}").strip().strip('"')
        pwd = input(f"{WHITE}ENTER PASSCODE: {RESET}")
        if path and pwd:
            decrypt_file(path, pwd)
    else:
        print("Exiting...")