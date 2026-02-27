import os
import librosa
import numpy as np
import pandas as pd
from pathlib import Path
import matplotlib.pyplot as plt

# --- CONFIGURAÇÃO DE CAMINHOS ---
RAW_DIR = Path("data/raw_audios")
REPORT_PATH = Path("data/relatorio_metodologico.csv")
DEBUG_PLOT_DIR = Path("data/debug_plots")

SNR_MIN = 10.0          # Baixamos de 20 para 10 (mais realista para smartphone)
STABILITY_MAX = 0.25    # Aumentamos de 0.12 para 0.25 (permite o tremor do PD)
DUR_MIN = 2.1

def analisar_qualidade(audio_path):
    """
    Valida os critérios de inclusão/exclusão usando Librosa.
    """
    y, sr = librosa.load(audio_path, sr=None)
    duration = librosa.get_duration(y=y, sr=sr)
    
    # 1. Critério: Clipping (Saturação)
    # Verificamos se o sinal atinge o limite digital 1.0 ou -1.0
    clipping_count = np.sum(np.abs(y) >= 0.98)
    clipping_ratio = clipping_count / len(y)
    
    # 2. Critério: SNR (Relação Sinal-Ruído)
    # Usamos o RMS para comparar a parte central (voz) com as bordas (ruído)
    rms = librosa.feature.rms(y=y)[0]
    snr_estimado = 20 * np.log10(np.max(rms) / (np.min(rms) + 1e-6))
    
    # 3. Critério: Estabilidade (Vogal Sustentada)
    # Se o desvio padrão do RMS for muito alto, houve quebra de voz
    rms_std = np.std(rms)

    # Lógica de Decisão (Status)
    falhas = []
    if duration < 2.5: falhas.append("Duração insuficiente (<2.5s)")
    if clipping_ratio > 0.01: falhas.append("Clipping excessivo")
    if snr_estimado < 20: falhas.append("Ruído de fundo alto (Baixo SNR)")
    if rms_std > 0.12: falhas.append("Instabilidade na vogal")

    status = "INCLUÍDO" if not falhas else "EXCLUÍDO"
    
    return {
        "audio": audio_path.name,
        "grupo": audio_path.parent.name,
        "duracao_seg": round(duration, 2),
        "snr_db": round(snr_estimado, 2),
        "estabilidade_rms": round(rms_std, 4),
        "clipping_percent": round(clipping_ratio * 100, 2),
        "criterios_falhos": " | ".join(falhas) if falhas else "Nenhum",
        "status": status
    }

def gerar_espectrograma(audio_path):
    """Gera visualização para conferência manual."""
    y, sr = librosa.load(audio_path, sr=None)
    plt.figure(figsize=(10, 4))
    D = librosa.amplitude_to_db(np.abs(librosa.stft(y)), ref=np.max)
    librosa.display.specshow(D, sr=sr, x_axis='time', y_axis='hz')
    plt.title(f"Espectrograma: {audio_path.name}")
    
    DEBUG_PLOT_DIR.mkdir(parents=True, exist_ok=True)
    plt.savefig(DEBUG_PLOT_DIR / f"{audio_path.stem}.png")
    plt.close()

def executar_validacao():
    registros = []
    for label in ['HC_AH', 'PD_AH']:
        folder = RAW_DIR / label
        if not folder.exists(): continue
        
        for audio in folder.glob("*.wav"):
            print(f"Validando: {audio.name}")
            info = analisar_qualidade(audio)
            registros.append(info)
            # Opcional: gerar imagem para os excluídos
            if info["status"] == "EXCLUÍDO":
                gerar_espectrograma(audio)
                
    df = pd.DataFrame(registros)
    df.to_csv(REPORT_PATH, index=False, sep=',', encoding='utf-8-sig')
    print(f"\nRelatório salvo em: {REPORT_PATH}")

if __name__ == "__main__":
    executar_validacao()