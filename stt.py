import speech_recognition as sr
import config

_recognizer = None

def get_recognizer():
    global _recognizer
    if _recognizer is None:
        _recognizer = sr.Recognizer()
        _recognizer.energy_threshold = 300
        _recognizer.dynamic_energy_threshold = True
        _recognizer.pause_threshold = 0.8
    return _recognizer

def listen_once(timeout=None, phrase_time_limit=None, language=None):
    s = config.load_settings()
    timeout = timeout if timeout is not None else s.get("listen_timeout", 5)
    phrase_time_limit = phrase_time_limit if phrase_time_limit is not None else s.get("phrase_limit", 8)
    language = language or s.get("language", "hi-IN")
    r = get_recognizer()
    try:
        with sr.Microphone() as source:
            r.adjust_for_ambient_noise(source, duration=0.5)
            audio = r.listen(source, timeout=timeout, phrase_time_limit=phrase_time_limit)
    except Exception:
        return None, None, None, None
    text = None
    try:
        text = r.recognize_google(audio, language=language)
    except Exception:
        try:
            text = r.recognize_google(audio, language="en-IN")
        except Exception:
            text = None
    raw = audio.get_raw_data()
    sr_rate = audio.sample_rate
    sw = audio.sample_width
    return text, raw, sr_rate, sw

def recognize_text(audio):
    r = get_recognizer()
    try:
        return r.recognize_google(audio, language=config.load_settings().get("language", "hi-IN"))
    except Exception:
        try:
            return r.recognize_google(audio, language="en-IN")
        except Exception:
            return None
