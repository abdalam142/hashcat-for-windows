import os
import sys
import ctypes
import threading
import time
import subprocess
from tkinter import filedialog, messagebox, Menu
import customtkinter as ctk

# --- Admin Elevation Logic ---
def is_admin():
    try: return ctypes.windll.shell32.IsUserAnAdmin()
    except: return False

def run_as_admin():
    if not is_admin():
        script = os.path.abspath(sys.argv[0])
        params = ' '.join([f'"{arg}"' for arg in sys.argv[1:]])
        ctypes.windll.shell32.ShellExecuteW(None, "runas", sys.executable, f'"{script}" {params}', None, 1)
        sys.exit()

# --- Styling & Configuration ---
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

class WingAirCracker(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("WingAir Cracker Pro v3.9 - Ultimate Validator")
        self.geometry("1100x1000")

        self.handshake_path = ""
        self.wordlist_path = ""
        self.hashcat_exe = "hashcat"
        self.hashcat_dir = ""
        
        self.setup_ui()
        self.setup_context_menu()
        
        # --- AUTO DISCOVERY (v4.7) ---
        self.auto_discover_engine()
        
        self.log(f"WingAir Cracker Engine v4.7 Initialized.")
        self.log("Ready for high-speed GPU auditing.")

    def auto_discover_engine(self):
        """Try to find hashcat.exe in current or subfolders automatically."""
        candidates = [
            os.path.join(SCRIPT_DIR, "hashcat.exe"),
            os.path.join(SCRIPT_DIR, "hashcat-7.1.2", "hashcat.exe"),
            os.path.join(SCRIPT_DIR, "hashcat-8.0.0", "hashcat.exe"),
        ]
        # Also check subdirectories
        for item in os.listdir(SCRIPT_DIR):
            subdir = os.path.join(SCRIPT_DIR, item)
            if os.path.isdir(subdir):
                hpath = os.path.join(subdir, "hashcat.exe")
                if os.path.exists(hpath): candidates.append(hpath)

        for c in candidates:
            if os.path.exists(c):
                self.hashcat_exe = f'"{c}"'
                self.hashcat_dir = os.path.dirname(c)
                self.path_status.configure(text=f"AUTO: {os.path.basename(c)}", text_color="#10B981")
                self.log(f"[AUTO] Discovered engine at: {c}")
                break

    def setup_context_menu(self):
        self.menu = Menu(self, tearoff=0)
        self.menu.add_command(label="Copy", command=lambda: self.focus_get().event_generate("<<Copy>>"))
        self.menu.add_command(label="Paste", command=lambda: self.focus_get().event_generate("<<Paste>>"))
        self.menu.add_command(label="Select All", command=lambda: self.focus_get().event_generate("<<SelectAll>>"))

        def popup(event):
            try: self.menu.tk_popup(event.x_root, event.y_root)
            finally: self.menu.grab_release()

        self.hash_entry.bind("<Button-3>", popup)
        self.log_box.bind("<Button-3>", popup)
        self.word_input.bind("<Button-3>", popup)

    def setup_ui(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.tabs = ctk.CTkTabview(self, segmented_button_selected_color="#FACC15")
        self.tabs.pack(fill="both", expand=True, padx=20, pady=20)
        
        self.tab_crack = self.tabs.add("🚀 RUN CRACK")
        self.tab_mask = self.tabs.add("👺 MASK DESIGNER")
        self.tab_wordlist = self.tabs.add("🛠️ WORDLIST MANAGER")
        self.tab_guides = self.tabs.add("📚 GUIDES")

        self.setup_crack_tab()
        self.setup_mask_tab()
        self.setup_wordlist_tab()
        self.setup_guides_tab()

        self.log_frame = ctk.CTkFrame(self, height=180, fg_color="#111827", corner_radius=10)
        self.log_frame.pack(fill="x", padx=20, pady=(0, 20))
        self.log_box = ctk.CTkTextbox(self.log_frame, height=130, font=("Consolas", 12), text_color="#10B981")
        self.log_box.pack(fill="both", padx=10, pady=10)

        self.admin_btn = ctk.CTkButton(self, text="🛡️ GET ADMIN", command=run_as_admin, fg_color="#F39C12", width=120)
        self.admin_btn.place(x=20, y=10)
        if is_admin(): self.admin_btn.configure(state="disabled", text="🛡️ ADMIN OK", fg_color="#10B981")

    def setup_crack_tab(self):
        self.tab_crack.grid_columnconfigure(0, weight=1)
        
        # Hashcat Path
        pframe = ctk.CTkFrame(self.tab_crack, fg_color="#1F2937")
        pframe.pack(fill="x", pady=5, padx=40)
        ctk.CTkButton(pframe, text="🎯 LOCATE HASHCAT.EXE", command=self.locate_hashcat, fg_color="#F39C12").pack(side="right", padx=10, pady=5)
        self.path_status = ctk.CTkLabel(pframe, text="Using system 'hashcat'")
        self.path_status.pack(side="right", padx=10)

        # Input Switch
        self.input_mode = ctk.CTkSegmentedButton(self.tab_crack, values=["FILE MODE", "MANUAL HASH"], command=self.ui_update)
        self.input_mode.pack(pady=10)
        self.input_mode.set("FILE MODE")

        self.file_frame = ctk.CTkFrame(self.tab_crack, fg_color="#374151")
        self.file_frame.pack(fill="x", pady=5, padx=40)
        ctk.CTkButton(self.file_frame, text="📂 LOAD HANDSHAKE", command=self.select_pcap, width=150).pack(side="left", padx=10)
        self.pcap_status = ctk.CTkLabel(self.file_frame, text="None")
        self.pcap_status.pack(side="left")

        self.manual_frame = ctk.CTkFrame(self.tab_crack, fg_color="#374151")
        ctk.CTkLabel(self.manual_frame, text="Mode:").pack(side="left", padx=5)
        self.hash_mode = ctk.CTkOptionMenu(self.manual_frame, values=["WPA2 [-m 22000]", "MD5 [-m 0]", "SHA256 [-m 1400]", "NTLM [-m 1000]"])
        self.hash_mode.pack(side="left", padx=5)
        self.hash_mode.set("WPA2 [-m 22000]") # Set default explicitly
        self.hash_entry = ctk.CTkEntry(self.manual_frame, placeholder_text="PASTE FULL HASH HERE", width=500)
        self.hash_entry.pack(side="left", padx=10, pady=10)

        # Crack Strategy
        self.strat_mode = ctk.CTkSegmentedButton(self.tab_crack, values=["WORDLIST", "MASK"], command=self.ui_update)
        self.strat_mode.pack(pady=10)
        self.strat_mode.set("WORDLIST")

        self.word_frame = ctk.CTkFrame(self.tab_crack, fg_color="#1F2937")
        self.word_frame.pack(fill="x", pady=5, padx=40)
        ctk.CTkButton(self.word_frame, text="📖 SELECT WORDLIST", command=self.select_word, width=150).pack(side="left", padx=10)
        self.word_status = ctk.CTkLabel(self.word_frame, text="None")
        self.word_status.pack(side="left")

        self.mask_frame = ctk.CTkFrame(self.tab_crack, fg_color="#1F2937")
        self.mask_label = ctk.CTkLabel(self.mask_frame, text="MASK ACTIVE: ?d?d?d?d?d?d?d?d", font=("Consolas", 18, "bold"))
        self.mask_label.pack(pady=10)

        self.crack_btn = ctk.CTkButton(self.tab_crack, text="💥 START GPU CRACK", command=self.run_crack, height=60, font=ctk.CTkFont(size=18, weight="bold"), fg_color="#059669")
        self.crack_btn.pack(pady=10, padx=60, fill="x")

        # --- INTERNAL RESULTS VAULT (v4.1) ---
        self.vault_frame = ctk.CTkFrame(self.tab_crack, fg_color="#064E3B", border_width=2, border_color="#10B981")
        self.vault_frame.pack(fill="both", expand=True, padx=40, pady=10)
        
        vault_header = ctk.CTkFrame(self.vault_frame, fg_color="transparent")
        vault_header.pack(fill="x", padx=10, pady=5)
        ctk.CTkLabel(vault_header, text="🏆 CRACKED PASSWORDS VAULT:", font=("Consolas", 14, "bold"), text_color="#FACC15").pack(side="left")
        
        self.vault_box = ctk.CTkTextbox(self.vault_frame, height=100, font=("Consolas", 14, "bold"), fg_color="#022C22", text_color="#F8FAFC")
        self.vault_box.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        self.show_btn = ctk.CTkButton(self.tab_crack, text="🔍 EXTRACT & DISPLAY RESULTS", command=self.show_results, height=45, font=ctk.CTkFont(weight="bold"), fg_color="#3B82F6")
        self.show_btn.pack(pady=10, padx=60, fill="x")

    def setup_context_menu(self):
        self.menu = Menu(self, tearoff=0)
        self.menu.add_command(label="Copy", command=lambda: self.focus_get().event_generate("<<Copy>>"))
        self.menu.add_command(label="Paste", command=lambda: self.focus_get().event_generate("<<Paste>>"))
        self.menu.add_command(label="Select All", command=lambda: self.focus_get().event_generate("<<SelectAll>>"))

        def popup(event):
            try: self.menu.tk_popup(event.x_root, event.y_root)
            finally: self.menu.grab_release()

        self.hash_entry.bind("<Button-3>", popup)
        self.log_box.bind("<Button-3>", popup)
        self.word_input.bind("<Button-3>", popup)
        self.vault_box.bind("<Button-3>", popup) # Bind to vault!

    def show_results(self):
        # 1. Determine parameters
        mode = "22000" if self.input_mode.get() == "FILE MODE" else self.hash_mode.get().split("[-m ")[1].replace("]", "")
        
        # 2. Build the target FILE (Hashcat --show REQUIRES a file)
        temp_show_file = os.path.join(SCRIPT_DIR, "show_temp.hash")
        
        if self.input_mode.get() == "MANUAL HASH":
            val = self.hash_entry.get().strip().split(":")[-1]
            if not val: return messagebox.showwarning("Error", "Paste hash first!")
            with open(temp_show_file, "w") as f: f.write(val)
            target = f'"{temp_show_file}"'
        else:
            if not self.handshake_path: return messagebox.showwarning("Error", "Select file first!")
            target = f'"{self.handshake_path}"'

        cmd = f'{self.hashcat_exe} -m {mode} {target} --show'
        self.log(f"VAULT SEARCH: {cmd}")
        
        try:
            # IMPORTANT: CWD MUST be hashcat_dir for it to find hashcat.potfile
            res = subprocess.check_output(cmd, shell=True, stderr=subprocess.STDOUT, 
                                          cwd=self.hashcat_dir if self.hashcat_dir else None,
                                          creationflags=subprocess.CREATE_NO_WINDOW).decode()
            if res.strip():
                # Display in Vault
                self.vault_box.delete("1.0", "end")
                self.vault_box.insert("1.0", f"🏆 PASSWORD UNLOCKED: \n\n{res.strip()}")
                self.log(f"SUCCESS: {res.strip()}")
                messagebox.showinfo("VICTORY", f"CRACKED PASSWORD:\n\n{res.strip()}")
            else:
                self.log("Not found in potfile. Run GPU CRACK first.")
                messagebox.showwarning("Empty", "Hashcat says this hash is not cracked yet in its history.")
        except Exception as e:
            self.log(f"Vault Error: {str(e)}")
            messagebox.showerror("Error", "Could not access results. Make sure Hashcat path is correct.")

    def setup_mask_tab(self):
        self.mask_rows = []
        scroll = ctk.CTkScrollableFrame(self.tab_mask, height=400)
        scroll.pack(fill="both", expand=True, padx=40)
        for i in range(12):
            f = ctk.CTkFrame(scroll)
            f.pack(fill="x", pady=2)
            ctk.CTkLabel(f, text=f"POS {i+1:02d}").pack(side="left", padx=10)
            opt = ctk.CTkOptionMenu(f, values=["Digits (0-9)", "Lowercase (a-z)", "Uppercase (A-Z)", "Symbols (!@#)"], command=lambda x: self.update_mask())
            opt.pack(side="left", padx=10)
            sw = ctk.CTkCheckBox(f, text="ON", command=lambda: self.update_mask())
            sw.pack(side="left")
            if i < 8: sw.select()
            self.mask_rows.append({"opt": opt, "sw": sw})
        self.mask_preview = ctk.CTkLabel(self.tab_mask, text="?d?d?d?d?d?d?d?d", font=("Consolas", 24))
        self.mask_preview.pack(pady=20)

    def setup_wordlist_tab(self):
        f = ctk.CTkFrame(self.tab_wordlist)
        f.pack(fill="both", expand=True, padx=40, pady=10)
        self.word_input = ctk.CTkTextbox(f, height=300)
        self.word_input.pack(fill="both", expand=True, padx=10, pady=10)
        ctk.CTkButton(self.tab_wordlist, text="💾 SAVE WORDLIST", command=self.save_word).pack(pady=10)

    def setup_guides_tab(self):
        t = ctk.CTkTextbox(self.tab_guides, font=("Consolas", 14))
        t.pack(fill="both", expand=True, padx=20, pady=20)
        t.insert("1.0", """--- WingAir Cracker Pro v4.6 Troubleshooting Guide ---

1. 'Failed to initialize NVIDIA RTC library' or 'CUDA SDK missing':
   - STATUS: NORMAL.
   - WHY: Hashcat is falling back to OpenCL. 
   - FIX: Your RTX 3050 is still working! For max speed, install 'NVIDIA CUDA Toolkit' from NVIDIA's website.

2. 'nvmlDeviceGetFanSpeed(): Not Supported':
   - STATUS: NORMAL.
   - WHY: Common on Laptops. Windows manages the fan, not Hashcat.

3. 'INFO: All hashes found as potfile':
   - STATUS: SUCCESS!
   - WHY: The password was already cracked before. 
   - ACTION: Use the 'EXTRACT & DISPLAY RESULTS' button to see it.

4. 'Separator unmatched':
   - STATUS: ERROR.
   - WHY: Wrong hash mode (e.g. trying to crack SHA256 as WPA2).
   - FIX: Use v4.4+ Auto-Detection or select correct mode manually.
""")
        t.configure(state="disabled")

    def ui_update(self, _=None):
        if self.input_mode.get() == "FILE MODE":
            self.manual_frame.pack_forget(); self.file_frame.pack(fill="x", pady=5, padx=40)
        else:
            self.file_frame.pack_forget(); self.manual_frame.pack(fill="x", pady=5, padx=40)
            
        if self.strat_mode.get() == "WORDLIST":
            self.mask_frame.pack_forget(); self.word_frame.pack(fill="x", pady=5, padx=40)
        else:
            self.word_frame.pack_forget(); self.mask_frame.pack(fill="x", pady=5, padx=40)

    def update_mask(self):
        m = {"Digits (0-9)": "?d", "Lowercase (a-z)": "?l", "Uppercase (A-Z)": "?u", "Symbols (!@#)": "?s"}
        mask = "".join([m[r["opt"].get()] for r in self.mask_rows if r["sw"].get()])
        self.mask_preview.configure(text=mask)
        self.mask_label.configure(text=f"MASK ACTIVE: {mask}")

    def locate_hashcat(self):
        f = filedialog.askopenfilename(filetypes=[("EXE", "*.exe")])
        if f:
            self.hashcat_exe = f'"{f}"'; self.hashcat_dir = os.path.dirname(f)
            self.path_status.configure(text=os.path.basename(f), text_color="#2ECC71")

    def select_pcap(self):
        f = filedialog.askopenfilename(); self.handshake_path = os.path.abspath(f) if f else ""
        self.pcap_status.configure(text=os.path.basename(f) if f else "None")

    def select_word(self):
        f = filedialog.askopenfilename(); self.wordlist_path = os.path.abspath(f) if f else ""
        self.word_status.configure(text=os.path.basename(f) if f else "None")

    def save_word(self):
        f = filedialog.asksaveasfilename(defaultextension=".txt")
        if f: 
            with open(f, "w") as file: file.write(self.word_input.get("1.0", "end"))

    def log(self, msg):
        self.log_box.insert("end", f"[{time.strftime('%H:%M:%S')}] {msg}\n"); self.log_box.see("end")

    def run_crack(self):
        # 1. Target
        if self.input_mode.get() == "FILE MODE":
            if not self.handshake_path: return messagebox.showwarning("Error", "Select file!")
            target = f'"{self.handshake_path}"'
        else:
            val = self.hash_entry.get().strip()
            if "..." in val: return messagebox.showerror("CRITICAL ERROR", "Truncated input detected (contains '...').\nYou MUST copy the FULL hash string from its source.")
            if not val: return messagebox.showwarning("Error", "Paste hash!")
            target_path = os.path.join(SCRIPT_DIR, f"target_{int(time.time())}.hash")
            with open(target_path, "w") as f: f.write(val.split(":")[-1])
            target = f'"{target_path}"'

        # 2. Mode Auto-Detection (v4.4 Premium Logic)
        if self.input_mode.get() == "MANUAL HASH":
            val_clean = val.split(":")[-1].strip()
            if len(val_clean) == 64 and all(c in "0123456789abcdefABCDEF" for c in val_clean):
                mode = "1400" # Force SHA-256
                self.log("AUTO-DETECT: SHA-256 Hash identified. Switching to -m 1400")
            elif val_clean.startswith("WPA"):
                mode = "22000" # Force WPA
                self.log("AUTO-DETECT: WPA Hash identified. Switching to -m 22000")
            else:
                mode = self.hash_mode.get().split("[-m ")[1].replace("]", "")
        else:
            mode = "22000"
        
        # 3. Strategy
        if self.strat_mode.get() == "WORDLIST":
            if not self.wordlist_path: return messagebox.showwarning("Error", "Select wordlist!")
            cmd = f'{self.hashcat_exe} -m {mode} {target} "{self.wordlist_path}" --status --status-timer=1'
        else:
            mask = self.mask_preview.cget("text")
            cmd = f'{self.hashcat_exe} -a 3 -m {mode} {target} {mask} --status --status-timer=1'

        self.log(f"LAUNCH: {cmd}")
        
        # Build the exact args list safely for subprocess auto-quoting
        # We strip explicit quotes we added for 'os.system' because Popen handles spaces itself if the path is in a list element
        clean_exe = self.hashcat_exe.strip('"')
        clean_target = target.strip('"')
        
        if self.strat_mode.get() == "WORDLIST":
            clean_wordlist = self.wordlist_path.strip('"') if self.wordlist_path else "" # should be validated above but safe
            args = ["cmd.exe", "/k", clean_exe, "-m", mode, clean_target, clean_wordlist, "--status", "--status-timer=1"]
        else:
            args = ["cmd.exe", "/k", clean_exe, "-a", "3", "-m", mode, clean_target, mask, "--status", "--status-timer=1"]
            
        # Use subprocess to launch a new console window safely
        subprocess.Popen(args, creationflags=subprocess.CREATE_NEW_CONSOLE, cwd=self.hashcat_dir if self.hashcat_dir else None)

if __name__ == "__main__":
    app = WingAirCracker(); app.mainloop()
