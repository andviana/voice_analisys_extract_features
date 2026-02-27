import numpy as np

def load_wav(path: str, target_sr: int = 16000):
    import soundfile as sf

    y, sr = sf.read(path, always_2d=False)
    y = np.asarray(y, dtype=float)

    # mono
    if y.ndim == 2:
        y = y.mean(axis=1)

    # resample se necessário
    if sr != target_sr:
        import librosa
        y = librosa.resample(y, orig_sr=sr, target_sr=target_sr)
        sr = target_sr

    return y, sr
