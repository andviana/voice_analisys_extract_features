import matplotlib.pyplot as plt
import librosa
import librosa.display
import pathlib
from utils.paths import PROCESSED_DIR, RAW_AUDIOS_DIR

# Diretório com os áudios
AUDIO_DIR = pathlib.Path(RAW_AUDIOS_DIR) / "PD_AH"

# Lista de arquivos de áudio
audio_files = list(AUDIO_DIR.glob("*.wav"))  # ajuste a extensão se necessário

# Define o tamanho da figura: altura proporcional ao número de áudios
fig, axes = plt.subplots(len(audio_files), 1, figsize=(10, 3 * len(audio_files)))

if len(audio_files) == 1:
    axes = [axes]  # garante que seja iterável mesmo com 1 áudio

for ax, audio_path in zip(axes, audio_files):
    # Carrega o áudio
    y, sr = librosa.load(audio_path, sr=None)

    # Plota o waveform
    librosa.display.waveshow(y, sr=sr, ax=ax)
    ax.set_title(f"Waveform: {audio_path.name}")
    ax.set_xlabel("Tempo (s)")
    ax.set_ylabel("Amplitude")

plt.tight_layout()
plt.show()
