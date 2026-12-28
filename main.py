import os, sys

# ensure base dir on path
BASE = os.path.dirname(os.path.abspath(__file__))
if BASE not in sys.path:
    sys.path.insert(0, BASE)

import config

def main():
    # If run with --cli, text-only mode
    if "--cli" in sys.argv:
        run_cli()
        return
    # GUI
    try:
        import gui
        gui.main()
    except Exception as e:
        print("GUI failed, falling back to CLI:", e)
        run_cli()

def run_cli():
    import tts, stt, system_check, commands, voiceprint, datetime
    vp = voiceprint.Voiceprint()
    now = datetime.datetime.now()
    greet = ("Good morning boss. Aaj date " + now.strftime("%d %B %Y") +
             " hai, aur time " + now.strftime("%I:%M %p") + " hai.")
    tts.speak(greet)
    print(greet)
    print("Type commands. 'help' for list. 'exit' to quit. 'voice' to listen.")
    while True:
        try:
            line = input("boss> ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if not line:
            continue
        if line.lower() == "voice":
            print("Listening...")
            text, raw, sr_rate, sw = stt.listen_once()
            if text is None:
                print("Kuch suna nahi.")
                tts.speak("Kuch suna nahi boss.")
                continue
            emb = voiceprint.embedding_from_audio(raw, sr_rate, sw)
            if emb is not None and not vp.verify(emb):
                print("Voice not recognized.")
                tts.speak("Voice match nahi hui boss.")
                continue
            print("Heard:", text)
            kind, msg = commands.parse_command(text)
            print(msg)
            tts.speak(msg)
            if kind == "EXIT":
                break
            if kind == "UNINSTALL":
                do_uninstall()
                break
            continue
        kind, msg = commands.parse_command(line)
        print(msg)
        tts.speak(msg)
        if kind == "EXIT":
            break
        if kind == "UNINSTALL":
            do_uninstall()
            break

def do_uninstall():
    import subprocess, os, config
    base = config.BASE_DIR
    bat_path = os.path.join(os.environ.get("TEMP", "C:\\Temp"), "jarvis_cleanup.bat")
    with open(bat_path, "w") as f:
        f.write("@echo off\n")
        f.write("timeout /t 2 /nobreak >nul\n")
        f.write(f'rmdir /s /q "{base}"\n')
        f.write("del \"%~f0\"\n")
    subprocess.Popen(["cmd", "/c", "start", "", bat_path], shell=True)
    sys.exit(0)

if __name__ == "__main__":
    main()
