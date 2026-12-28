import os, json, time
import numpy as np
from scipy.io import wavfile
from scipy.signal import get_window
import config

VOICEPRINT_FILE = os.path.join(config.DATA_DIR, "voiceprint.json")

def _preemphasis(sig, coeff=0.97):
    return np.append(sig[0], sig[1:] - coeff * sig[:-1])

def _frames(sig, frame_size, hop):
    n = len(sig)
    num = 1 + (n - frame_size) // hop
    if num <= 0:
        return np.zeros((1, frame_size))
    idx = np.arange(frame_size)[None, :] + np.arange(num)[:, None] * hop
    return sig[idx]

def _mel_filterbank(nfft, nfilt=26, sr=16000, low=0, high=None):
    if high is None:
        high = sr / 2
    def mel(f):
        return 2595 * np.log10(1 + f / 700.0)
    def invmel(m):
        return 700 * (10 ** (m / 2595.0) - 1)
    mel_low = mel(low)
    mel_high = mel(high)
    pts = np.linspace(mel_low, mel_high, nfilt + 2)
    hz = invmel(pts)
    bins = np.floor((nfft + 1) * hz / sr).astype(int)
    fbank = np.zeros((nfilt, nfft // 2 + 1))
    for i in range(nfilt):
        l, c, r = bins[i], bins[i + 1], bins[i + 2]
        for j in range(l, c):
            fbank[i, j] = (j - l) / max(c - l, 1)
        for j in range(c, r):
            fbank[i, j] = (r - j) / max(r - c, 1)
    return fbank

_MEL_CACHE = {}
def _mel(sr):
    key = sr
    if key not in _MEL_CACHE:
        _MEL_CACHE[key] = _mel_filterbank(512, 26, sr)
    return _MEL_CACHE[key]

def mfcc(sig, sr=16000, n_mfcc=13):
    sig = sig.astype(np.float64)
    if np.max(np.abs(sig)) > 0:
        sig = sig / np.max(np.abs(sig))
    sig = _preemphasis(sig)
    frame_size = int(0.025 * sr)
    hop = int(0.010 * sr)
    frames = _frames(sig, frame_size, hop)
    if len(frames) == 0:
        return np.zeros((1, n_mfcc))
    frames = frames * get_window("hamming", frame_size, fftbins=True)[None, :]
    mag = np.abs(np.fft.rfft(frames, n=512))
    pow_spec = (mag ** 2) / 512.0
    fbank = _mel(sr)
    mel_energy = np.dot(pow_spec, fbank.T)
    mel_energy = np.where(mel_energy == 0, np.finfo(float).eps, mel_energy)
    log_mel = np.log(mel_energy)
    n = log_mel.shape[1]
    dct = np.zeros((n_mfcc, n))
    for k in range(n_mfcc):
        for i in range(n):
            dct[k, i] = np.cos(np.pi * k * (2 * i + 1) / (2 * n))
    mfccs = np.dot(log_mel, dct.T)
    return mfccs

def embedding_from_audio(raw_bytes, sample_rate=16000, sample_width=2):
    if sample_width == 2:
        sig = np.frombuffer(raw_bytes, dtype=np.int16).astype(np.float64)
    elif sample_width == 4:
        sig = np.frombuffer(raw_bytes, dtype=np.int32).astype(np.float64)
    else:
        sig = np.frombuffer(raw_bytes, dtype=np.int8).astype(np.float64)
    if len(sig) < sample_rate * 0.5:
        return None
    m = mfcc(sig, sr=sample_rate)
    if m.shape[0] < 2:
        return None
    feat = np.concatenate([m.mean(axis=0), m.std(axis=0)])
    nrm = np.linalg.norm(feat)
    if nrm > 0:
        feat = feat / nrm
    return feat.tolist()

def cosine(a, b):
    a = np.array(a, dtype=float)
    b = np.array(b, dtype=float)
    na = np.linalg.norm(a)
    nb = np.linalg.norm(b)
    if na == 0 or nb == 0:
        return 0.0
    return float(np.dot(a, b) / (na * nb))

class Voiceprint:
    def __init__(self):
        self.data = None
        self._load()
    def _load(self):
        try:
            if os.path.exists(VOICEPRINT_FILE):
                with open(VOICEPRINT_FILE, "r", encoding="utf-8") as f:
                    self.data = json.load(f)
        except Exception:
            self.data = None
    def is_enrolled(self):
        return bool(self.data and "embedding" in self.data)
    def enroll(self, embedding):
        self.data = {"embedding": embedding, "enrolled_at": time.time()}
        try:
            with open(VOICEPRINT_FILE, "w", encoding="utf-8") as f:
                json.dump(self.data, f)
        except Exception:
            pass
    def verify(self, embedding, threshold=0.72):
        if not self.is_enrolled():
            return True
        return cosine(embedding, self.data["embedding"]) >= threshold
    def reset(self):
        self.data = None
        try:
            if os.path.exists(VOICEPRINT_FILE):
                os.remove(VOICEPRINT_FILE)
        except Exception:
            pass
