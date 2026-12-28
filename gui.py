import os, threading, datetime
import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, filedialog

import config, tts, stt, system_check, commands, voiceprint

vp = voiceprint.Voiceprint()

class JarvisApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Jarvis Agent - Boss ka assistant")
        self.root.geometry("780x620")
        self.root.configure(bg="#0b1020")
        self.listening = False
        self.auto_listen = config.load_settings().get("auto_listen", False)
        self.voice_enabled = config.load_settings().get("voice_enabled", True)
        self._build()
        self.root.after(500, self._startup)

    def _build(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except Exception:
            pass
        hdr = tk.Frame(self.root, bg="#0b1020")
        hdr.pack(fill="x", padx=12, pady=8)
        tk.Label(hdr, text="JARVIS AGENT", font=("Segoe UI", 18, "bold"), fg="#00e5ff", bg="#0b1020").pack(side="left")
        self.voice_toggle_btn = tk.Button(hdr, text="Voice: ON" if self.voice_enabled else "Voice: OFF",
                                         command=self.toggle_voice_enabled,
                                         bg="#00e5ff" if self.voice_enabled else "#555",
                                         fg="#000" if self.voice_enabled else "#fff",
                                         font=("Segoe UI", 9, "bold"))
        self.voice_toggle_btn.pack(side="right", padx=6)
        self.status_lbl = tk.Label(hdr, text="Ready", font=("Segoe UI", 10), fg="#9aa", bg="#0b1020")
        self.status_lbl.pack(side="right")
        nb = ttk.Notebook(self.root)
        nb.pack(fill="both", expand=True, padx=12, pady=6)
        cmd_tab = tk.Frame(nb, bg="#0b1020")
        nb.add(cmd_tab, text="Command")
        self._build_cmd_tab(cmd_tab)
        voice_tab = tk.Frame(nb, bg="#0b1020")
        nb.add(voice_tab, text="Voice")
        self._build_voice_tab(voice_tab)
        sys_tab = tk.Frame(nb, bg="#0b1020")
        nb.add(sys_tab, text="System")
        self._build_sys_tab(sys_tab)
        set_tab = tk.Frame(nb, bg="#0b1020")
        nb.add(set_tab, text="Settings")
        self._build_settings_tab(set_tab)
        logf = tk.Frame(self.root, bg="#0b1020")
        logf.pack(fill="both", expand=True, padx=12, pady=6)
        tk.Label(logf, text="Activity log", fg="#9aa", bg="#0b1020").pack(anchor="w")
        self.log = scrolledtext.ScrolledText(logf, height=10, bg="#050816", fg="#cfd8dc", font=("Consolas", 9))
        self.log.pack(fill="both", expand=True)

    def _build_cmd_tab(self, parent):
        f = tk.Frame(parent, bg="#0b1020")
        f.pack(fill="x", padx=8, pady=8)
        tk.Label(f, text="Type command:", fg="#9aa", bg="#0b1020").pack(anchor="w")
        row = tk.Frame(f, bg="#0b1020")
        row.pack(fill="x", pady=4)
        self.cmd_entry = tk.Entry(row, font=("Segoe UI", 12), bg="#1a2238", fg="#fff", insertbackground="#fff")
        self.cmd_entry.pack(side="left", fill="x", expand=True, ipady=6)
        self.cmd_entry.bind("<Return>", lambda e: self.run_text_command())
        tk.Button(row, text="Run", command=self.run_text_command, bg="#00e5ff", fg="#000", font=("Segoe UI", 10, "bold")).pack(side="left", padx=6)
        tk.Button(row, text="Voice Cmd", command=self.run_voice_command, bg="#7c4dff", fg="#fff", font=("Segoe UI", 10, "bold")).pack(side="left")
        qf = tk.Frame(parent, bg="#0b1020")
        qf.pack(fill="x", padx=8, pady=6)
        for label, cmd in [("System Info","system info"), ("Screenshot","screenshot"), ("Lock","lock"),
                           ("Processes","processes"), ("List C:\\","list C:\\"), ("Help","help")]:
            tk.Button(qf, text=label, command=lambda c=cmd: self._quick(c), bg="#1a2238", fg="#cfd8dc",
                      font=("Segoe UI", 9)).pack(side="left", padx=3, pady=2)

    def _build_voice_tab(self, parent):
        f = tk.Frame(parent, bg="#0b1020")
        f.pack(fill="both", expand=True, padx=8, pady=8)
        tk.Label(f, text="Voice enrollment: record your voice so Jarvis only obeys you.", fg="#9aa", bg="#0b1020").pack(anchor="w")
        row = tk.Frame(f, bg="#0b1020")
        row.pack(fill="x", pady=6)
        tk.Button(row, text="Enroll My Voice (5s)", command=self.enroll_voice, bg="#00e5ff", fg="#000", font=("Segoe UI", 10, "bold")).pack(side="left", padx=4)
        tk.Button(row, text="Reset Voiceprint", command=self.reset_voice, bg="#ff5252", fg="#fff", font=("Segoe UI", 10, "bold")).pack(side="left", padx=4)
        self.voice_status = tk.Label(f, text="Voiceprint: " + ("Enrolled" if vp.is_enrolled() else "Not enrolled"),
                                    fg="#cfd8dc", bg="#0b1020")
        self.voice_status.pack(anchor="w", pady=4)
        tk.Label(f, text="Mode:", fg="#9aa", bg="#0b1020").pack(anchor="w", pady=(10,2))
        self.auto_var = tk.BooleanVar(value=self.auto_listen)
        tk.Checkbutton(f, text="Continuous listening mode", variable=self.auto_var, command=self.toggle_auto,
                       bg="#0b1020", fg="#cfd8dc", selectcolor="#1a2238").pack(anchor="w")
        tk.Button(f, text="Start Listening (one command)", command=self.run_voice_command, bg="#7c4dff", fg="#fff",
                  font=("Segoe UI", 10, "bold")).pack(pady=8, anchor="w")
        vrow = tk.Frame(f, bg="#0b1020")
        vrow.pack(fill="x", pady=6)
        self.voice_onoff_btn = tk.Button(vrow, text="Voice Listening: ON" if self.voice_enabled else "Voice Listening: OFF",
                                         command=self.toggle_voice_enabled,
                                         bg="#00e5ff" if self.voice_enabled else "#ff5252",
                                         fg="#000" if self.voice_enabled else "#fff",
                                         font=("Segoe UI", 10, "bold"))
        self.voice_onoff_btn.pack(side="left", padx=4)
        tk.Button(vrow, text="Test Microphone", command=self.test_mic, bg="#1a2238", fg="#cfd8dc",
                  font=("Segoe UI", 10, "bold")).pack(side="left", padx=4)
        self.mic_status = tk.Label(f, text="Mic: not tested", fg="#9aa", bg="#0b1020")
        self.mic_status.pack(anchor="w", pady=2)

    def _build_sys_tab(self, parent):
        f = tk.Frame(parent, bg="#0b1020")
        f.pack(fill="both", expand=True, padx=8, pady=8)
        tk.Button(f, text="Refresh System Report", command=self.refresh_sys, bg="#00e5ff", fg="#000",
                  font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=4)
        self.sys_text = scrolledtext.ScrolledText(f, height=18, bg="#050816", fg="#cfd8dc", font=("Consolas", 9))
        self.sys_text.pack(fill="both", expand=True)
        self.refresh_sys()

    def _build_settings_tab(self, parent):
        f = tk.Frame(parent, bg="#0b1020")
        f.pack(fill="both", expand=True, padx=8, pady=8)
        s = config.load_settings()
        tk.Label(f, text="Voice:", fg="#9aa", bg="#0b1020").grid(row=0, column=0, sticky="w", pady=4)
        self.voice_var = tk.StringVar(value=s.get("voice", "hi-IN-MadhurNeural"))
        voices = [v[0] for v in tts.list_voices()]
        if not voices:
            voices = ["hi-IN-MadhurNeural", "en-GB-RyanNeural", "en-IN-PrabhatNeural"]
        ttk.Combobox(f, textvariable=self.voice_var, values=voices, width=32).grid(row=0, column=1, pady=4)
        tk.Label(f, text="Language (STT):", fg="#9aa", bg="#0b1020").grid(row=1, column=0, sticky="w", pady=4)
        self.lang_var = tk.StringVar(value=s.get("language", "hi-IN"))
        ttk.Combobox(f, textvariable=self.lang_var, values=["hi-IN","en-IN","en-US"], width=32).grid(row=1, column=1, pady=4)
        tk.Label(f, text="Listen timeout (s):", fg="#9aa", bg="#0b1020").grid(row=2, column=0, sticky="w", pady=4)
        self.to_var = tk.IntVar(value=s.get("listen_timeout", 5))
        tk.Spinbox(f, from_=2, to=20, textvariable=self.to_var, width=32).grid(row=2, column=1, pady=4)
        tk.Button(f, text="Save Settings", command=self.save_settings, bg="#00e5ff", fg="#000",
                  font=("Segoe UI", 10, "bold")).grid(row=3, column=0, columnspan=2, pady=10, sticky="w")
        tk.Label(f, text="Danger zone:", fg="#ff5252", bg="#0b1020").grid(row=5, column=0, sticky="w", pady=(20,4))
        tk.Button(f, text="Uninstall Agent (remove all)", command=self.uninstall, bg="#ff5252", fg="#fff",
                  font=("Segoe UI", 10, "bold")).grid(row=6, column=0, columnspan=2, sticky="w")

    def log_msg(self, msg):
        ts = datetime.datetime.now().strftime("%H:%M:%S")
        self.log.insert("end", f"[{ts}] {msg}\n")
        self.log.see("end")

    def set_status(self, text):
        self.status_lbl.config(text=text)

    def _startup(self):
        info = system_check.gather()
        self.log_msg("System check complete.")
        self.refresh_sys()
        now = datetime.datetime.now()
        date_str = now.strftime("%d %B %Y")
        time_str = now.strftime("%I:%M %p")
        greet = f"Good morning boss. Aaj date {date_str} hai, aur time {time_str} hai."
        tts.speak(greet)
        self.log_msg(greet)

    def refresh_sys(self):
        info = system_check.gather()
        self.sys_text.delete("1.0", "end")
        for k, v in info.items():
            self.sys_text.insert("end", f"{k}: {v}\n")

    def run_text_command(self):
        cmd = self.cmd_entry.get().strip()
        if not cmd:
            return
        self.cmd_entry.delete(0, "end")
        self.log_msg(f"> {cmd}")
        self.set_status("Running...")
        threading.Thread(target=self._exec_text, args=(cmd,), daemon=True).start()

    def _exec_text(self, cmd):
        kind, msg = commands.parse_command(cmd)
        if kind == "EXIT":
            self.log_msg(msg)
            tts.speak(msg)
            self.root.after(0, self.root.destroy)
            return
        if kind == "UNINSTALL":
            self.root.after(0, self.uninstall)
            return
        self.log_msg(msg)
        tts.speak(msg)
        self.set_status("Ready")

    def run_voice_command(self):
        if not self.voice_enabled:
            self.log_msg("Voice is OFF. Turn it ON first.")
            tts.speak("Voice off hai boss. Pehle voice on karo.")
            return
        if self.listening:
            return
        self.listening = True
        self.set_status("Listening...")
        self.log_msg("Listening...")
        threading.Thread(target=self._voice_flow, daemon=True).start()

    def _voice_flow(self):
        text, raw, sr_rate, sw = stt.listen_once()
        if text is None:
            self.log_msg("Kuch suna nahi boss.")
            tts.speak("Kuch suna nahi boss.")
            self.listening = False
            self.set_status("Ready")
            return
        emb = voiceprint.embedding_from_audio(raw, sr_rate, sw)
        if emb is not None and not vp.verify(emb):
            self.log_msg(f"Voice not recognized: {text}")
            tts.speak("Aapki voice match nahi hui boss. Command ignore kar raha hoon.")
            self.listening = False
            self.set_status("Ready")
            return
        self.log_msg(f"Voice: {text}")
        kind, msg = commands.parse_command(text)
        if kind == "EXIT":
            self.log_msg(msg)
            tts.speak(msg)
            self.root.after(0, self.root.destroy)
            self.listening = False
            return
        if kind == "UNINSTALL":
            self.root.after(0, self.uninstall)
            self.listening = False
            return
        self.log_msg(msg)
        tts.speak(msg)
        self.listening = False
        self.set_status("Ready")
        if self.auto_var.get():
            self.root.after(500, self.run_voice_command)

    def enroll_voice(self):
        self.log_msg("Enrolling voice: speak for 5 seconds...")
        tts.speak("Boss, 5 seconds tak boliye, main aapki voice record kar raha hoon.")
        def worker():
            import speech_recognition as sr
            r = stt.get_recognizer()
            try:
                with sr.Microphone() as source:
                    r.adjust_for_ambient_noise(source, duration=0.5)
                    audio = r.listen(source, timeout=8, phrase_time_limit=6)
                raw = audio.get_raw_data()
                emb = voiceprint.embedding_from_audio(raw, audio.sample_rate, audio.sample_width)
                if emb is None:
                    self.log_msg("Recording too short. Try again.")
                    tts.speak("Recording chhoti thi boss. Phir se try karo.")
                    return
                vp.enroll(emb)
                self.voice_status.config(text="Voiceprint: Enrolled")
                self.log_msg("Voice enrolled successfully.")
                tts.speak("Voice enroll ho gayi boss. Ab main sirf aapki voice sununga.")
            except Exception as e:
                self.log_msg(f"Enroll error: {e}")
                tts.speak("Enroll mein error aaya boss.")
        threading.Thread(target=worker, daemon=True).start()

    def reset_voice(self):
        vp.reset()
        self.voice_status.config(text="Voiceprint: Not enrolled")
        self.log_msg("Voiceprint reset.")
        tts.speak("Voiceprint reset ho gayi boss.")

    def toggle_voice_enabled(self):
        self.voice_enabled = not self.voice_enabled
        s = config.load_settings()
        s["voice_enabled"] = self.voice_enabled
        config.save_settings(s)
        label_hdr = "Voice: ON" if self.voice_enabled else "Voice: OFF"
        label_tab = "Voice Listening: ON" if self.voice_enabled else "Voice Listening: OFF"
        self.voice_toggle_btn.config(text=label_hdr,
                                    bg="#00e5ff" if self.voice_enabled else "#555",
                                    fg="#000" if self.voice_enabled else "#fff")
        self.voice_onoff_btn.config(text=label_tab,
                                   bg="#00e5ff" if self.voice_enabled else "#ff5252",
                                   fg="#000" if self.voice_enabled else "#fff")
        self.log_msg("Voice " + ("ON" if self.voice_enabled else "OFF"))
        tts.speak("Voice on hai boss." if self.voice_enabled else "Voice off hai boss.")

    def test_mic(self):
        def worker():
            try:
                import speech_recognition as sr
                r = stt.get_recognizer()
                with sr.Microphone() as source:
                    r.adjust_for_ambient_noise(source, duration=0.5)
                    audio = r.listen(source, timeout=4, phrase_time_limit=4)
                text = None
                try:
                    text = r.recognize_google(audio, language=config.load_settings().get("language", "hi-IN"))
                except Exception:
                    text = None
                if text:
                    self.mic_status.config(text=f"Mic OK: heard '{text}'")
                    self.log_msg(f"Mic test OK: {text}")
                    tts.speak("Microphone kaam kar raha hai boss.")
                else:
                    self.mic_status.config(text="Mic OK but no speech recognized")
                    self.log_msg("Mic opened but no speech recognized.")
                    tts.speak("Mic khul gaya boss, par speech recognize nahi hui.")
            except Exception as e:
                self.mic_status.config(text=f"Mic error: {str(e)[:60]}")
                self.log_msg(f"Mic test error: {e}")
                tts.speak("Microphone access nahi mila boss. Windows settings mein mic permission check karo.")
        threading.Thread(target=worker, daemon=True).start()

    def toggle_auto(self):
        self.auto_listen = self.auto_var.get()
        s = config.load_settings()
        s["auto_listen"] = self.auto_listen
        config.save_settings(s)

    def save_settings(self):
        s = config.load_settings()
        s["voice"] = self.voice_var.get()
        s["language"] = self.lang_var.get()
        s["listen_timeout"] = int(self.to_var.get())
        config.save_settings(s)
        self.log_msg("Settings saved.")
        tts.speak("Settings save ho gayi boss.")

    def _quick(self, cmd):
        self.cmd_entry.delete(0, "end")
        self.cmd_entry.insert(0, cmd)
        self.run_text_command()

    def uninstall(self):
        if not messagebox.askyesno("Uninstall", "Agent aur uske saare data delete ho jayenge. Sure?"):
            return
        self.log_msg("Uninstalling...")
        tts.speak("Uninstall ho raha hai boss. System clean kar raha hoon.")
        base = config.BASE_DIR
        bat_path = os.path.join(os.environ.get("TEMP", "C:\\Temp"), "jarvis_cleanup.bat")
        with open(bat_path, "w") as f:
            f.write("@echo off\n")
            f.write("timeout /t 2 /nobreak >nul\n")
            f.write(f'rmdir /s /q "{base}"\n')
            f.write("del \"%~f0\"\n")
        import subprocess
        subprocess.Popen(["cmd", "/c", "start", "", bat_path], shell=True)
        self.root.destroy()

def main():
    root = tk.Tk()
    app = JarvisApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()
