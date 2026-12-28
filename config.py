import os, json, sys

if getattr(sys, "frozen", False):
    BASE_DIR = os.path.dirname(sys.executable)
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DATA_DIR = os.path.join(BASE_DIR, "data")
LOG_DIR = os.path.join(BASE_DIR, "logs")
TEMP_DIR = os.path.join(BASE_DIR, "temp")
for d in (DATA_DIR, LOG_DIR, TEMP_DIR):
    os.makedirs(d, exist_ok=True)

SETTINGS_FILE = os.path.join(DATA_DIR, "settings.json")
HISTORY_FILE = os.path.join(DATA_DIR, "history.json")

DEFAULT_SETTINGS = {
    "voice": "hi-IN-MadhurNeural",
    "voice_rate": "+0%",
    "voice_volume": "+0%",
    "listen_timeout": 5,
    "phrase_limit": 8,
    "language": "hi-IN",
    "wake_word": "jarvis",
    "auto_listen": False,
    "voice_enabled": True,
    "startup_report": True,
}

def load_settings():
    try:
        if os.path.exists(SETTINGS_FILE):
            with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
                s = json.load(f)
            merged = dict(DEFAULT_SETTINGS)
            merged.update(s)
            return merged
    except Exception:
        pass
    return dict(DEFAULT_SETTINGS)

def save_settings(s):
    try:
        with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
            json.dump(s, f, indent=2, ensure_ascii=False)
    except Exception:
        pass
