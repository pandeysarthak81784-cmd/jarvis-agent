import os, asyncio, subprocess, tempfile, time
import config

try:
    import edge_tts
    EDGE_OK = True
except Exception:
    EDGE_OK = False

try:
    import pyttsx3
    PYTE_OK = True
except Exception:
    PYTE_OK = False

try:
    import winsound
    WINSOUND_OK = True
except Exception:
    WINSOUND_OK = False

FFMPEG = None
try:
    import imageio_ffmpeg
    FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
except Exception:
    pass

_engine = None

def _get_pyttsx():
    global _engine
    if _engine is None and PYTE_OK:
        try:
            _engine = pyttsx3.init()
        except Exception:
            _engine = None
    return _engine

def _play_wav(path):
    if WINSOUND_OK:
        try:
            winsound.PlaySound(path, winsound.SND_FILENAME | winsound.SND_NODEFAULT)
            return True
        except Exception:
            pass
    return False

def speak(text, voice=None, rate=None, volume=None, blocking=True):
    if not text:
        return False
    s = config.load_settings()
    voice = voice or s.get("voice", "hi-IN-MadhurNeural")
    rate = rate or s.get("voice_rate", "+0%")
    volume = volume or s.get("voice_volume", "+0%")
    if EDGE_OK and FFMPEG:
        try:
            tmp_mp3 = os.path.join(config.TEMP_DIR, "tts.mp3")
            tmp_wav = os.path.join(config.TEMP_DIR, "tts.wav")
            async def gen():
                c = edge_tts.Communicate(text, voice, rate=rate, volume=volume)
                await c.save(tmp_mp3)
            asyncio.run(gen())
            subprocess.run([FFMPEG, "-y", "-i", tmp_mp3, tmp_wav],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
            if blocking:
                _play_wav(tmp_wav)
            else:
                import threading
                threading.Thread(target=_play_wav, args=(tmp_wav,), daemon=True).start()
            return True
        except Exception:
            pass
    eng = _get_pyttsx()
    if eng is not None:
        try:
            eng.say(text)
            if blocking:
                eng.runAndWait()
            return True
        except Exception:
            pass
    return False

def list_voices():
    if not EDGE_OK:
        return []
    try:
        async def get():
            return await edge_tts.list_voices()
        voices = asyncio.run(get())
        out = []
        for v in voices:
            name = v.get("ShortName", "")
            if any(k in name for k in ("hi-IN", "en-IN", "en-GB")):
                out.append((name, v.get("FriendlyName", name)))
        return out
    except Exception:
        return []
