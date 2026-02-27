import librosa
import numpy as np
import scipy.signal as signal
import os

def load_and_convert_to_mono(file_path):
    """
    Carrega o áudio e converte para mono se necessário. 
    Mantém a taxa de 8kHz da base original de Shen et al.[cite: 10, 1040].
    """
    y, sr = librosa.load(file_path, sr=8000, mono=True)
    return y, sr

def remove_dc_offset(y):
    """
    Remove o DC offset subtraindo a média, garantindo a simetria do histograma 
    para a Entropia de Tsallis[cite: 1872].
    """
    return y - np.mean(y)

def apply_bandpass_filter(y, sr, lowcut=80.0, highcut=3900.0):
    """
    Aplica filtro Butterworth de 4ª ordem. 
    Nota: highcut limitado a <4000Hz devido à taxa de 8kHz.
    """
    nyq = 0.5 * sr
    low = lowcut / nyq
    high = highcut / nyq
    b, a = signal.butter(4, [low, high], btype='band')
    return signal.lfilter(b, a, y)

def normalize_amplitude(y):
    """
    Rescala o sinal para o intervalo [-1, 1] conforme Iyer et al.[cite: 436, 1211].
    """
    max_val = np.max(np.abs(y))
    if max_val > 0:
        return y / max_val
    return y

def trim_silence_and_segment(y, sr, top_db=20):
    """
    Remove silêncios iniciais/finais e extrai o segmento estável[cite: 437, 1211].
    Shen et al. utilizam Audacity/limiares de energia para esta etapa[cite: 434].
    """
    y_trimmed, _ = librosa.effects.trim(y, top_db=top_db)
    # Seleção da porção central estável (ex: 2 segundos) 
    target_samples = 2 * sr
    if len(y_trimmed) > target_samples:
        start = (len(y_trimmed) - target_samples) // 2
        y_trimmed = y_trimmed[start : start + target_samples]
    return y_trimmed

def preprocess_audio_pipeline(file_path):
    """
    Função mestra que executa o pipeline sequencial de Shen et al. 2025.
    """
    # 1. Carga e Mono [cite: 1207]
    y, sr = load_and_convert_to_mono(file_path)
    
    # 2. Limpeza de Offset [cite: 1872]
    y = remove_dc_offset(y)
    
    # 3. Filtragem Acústica 
    y = apply_bandpass_filter(y, sr)
    
    # 4. Normalização de Amplitude [-1, 1] [cite: 436, 1211]
    y = normalize_amplitude(y)
    
    # 5. Segmentação do trecho estável [cite: 1212, 1876]
    y_final = trim_silence_and_segment(y, sr)
    
    return y_final, sr

# Exemplo de execução para as pastas HC e PD
# pastas = ['HC', 'PD']
# for pasta in pastas:
#     for arquivo in os.listdir(pasta):
#         y_proc, sr = preprocess_audio_pipeline(os.path.join(pasta, arquivo))