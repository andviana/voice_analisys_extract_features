import librosa
import numpy as np
import pandas as pd

from pathlib import Path

import matplotlib.pyplot as plt
import librosa.display
from utils.paths import PROJECT_ROOT, RAW_AUDIOS_DIR, INCL_DUR_MIN, INCL_SNR_MIN, INCL_CLIPPING_MAX


# --- CONFIGURAÇÕES DE CAMINHOS ---
BASE_DIR = PROJECT_ROOT
RAW_DIR = RAW_AUDIOS_DIR
REPORT_PATH = BASE_DIR / "data/relatorio_validacao_final.csv"
DEBUG_PLOT_DIR = BASE_DIR / "data/debug_plots"

# --- CRITÉRIOS DE "RESGATE" (MÁXIMA INCLUSÃO) ---
DUR_MIN = INCL_DUR_MIN           
SNR_MIN = INCL_SNR_MIN  
CLIPPING_MAX = INCL_CLIPPING_MAX  

def analisar_qualidade_resgate(audio_path):
    try:
        y, sr = librosa.load(audio_path, sr=None)
        duration = librosa.get_duration(y=y, sr=sr)
        
        # SNR Dinâmico
        rms = librosa.feature.rms(y=y)[0]
        voice_level = np.percentile(rms, 95) + 1e-7
        noise_level = np.percentile(rms, 5) + 1e-7
        snr_db = 20 * np.log10(voice_level / noise_level)
        
        # Clipping
        clipping_ratio = np.mean(np.abs(y) >= 0.95)
        
        falhas = []
        if duration < DUR_MIN: 
            falhas.append(f"Curto ({duration:.1f}s)")
        if snr_db < SNR_MIN: 
            falhas.append(f"Ruído Extremo ({snr_db:.1f}dB)")
        if clipping_ratio > CLIPPING_MAX: 
            falhas.append(f"Saturação Grave ({clipping_ratio*100:.1f}%)")
            
        status = "INCLUÍDO" if not falhas else "EXCLUÍDO"
        
        return {
            "audio": audio_path.name,
            "path": audio_path, # Guardamos o path para o gráfico
            "grupo": audio_path.parent.name,
            "duracao_seg": round(duration, 2),
            "snr_db": round(snr_db, 2),
            "clipping_percent": round(clipping_ratio * 100, 2),
            "motivos_exclusao": " | ".join(falhas) if falhas else "Nenhum",
            "status": status
        }
    except Exception as e:
        return {"audio": audio_path.name, "status": "ERRO", "motivos_exclusao": str(e)}

def gerar_espectrograma(audio_path, nome_arquivo):
    """Gera visualização para conferência manual de áudios excluídos."""
    try:
        y, sr = librosa.load(audio_path, sr=None)
        plt.figure(figsize=(10, 4))
        # STFT e conversão para DB
        D = librosa.amplitude_to_db(np.abs(librosa.stft(y)), ref=np.max)
        librosa.display.specshow(D, sr=sr, x_axis='time', y_axis='hz')
        plt.colorbar(format='%+2.0f dB')
        plt.title(f"Espectrograma (EXCLUÍDO): {nome_arquivo}")
        
        DEBUG_PLOT_DIR.mkdir(parents=True, exist_ok=True)
        plt.savefig(DEBUG_PLOT_DIR / f"{Path(nome_arquivo).stem}.png")
        plt.close()
    except:
        pass

def executar_processamento():
    print(f"Iniciando validação de Dados em: {RAW_DIR}")
    registros = []
    # Filtrar arquivos do sistema (._)
    arquivos = [p for p in RAW_DIR.rglob("*.wav") if not p.name.startswith("._")]
    
    for i, path in enumerate(arquivos):
        resultado = analisar_qualidade_resgate(path)
        
        # Se for excluído, geramos o gráfico para você ver o motivo (ex: o ruído de 1.4dB)
        if resultado["status"] == "EXCLUÍDO" and "path" in resultado:
            print(f"[{i+1}/{len(arquivos)}] Gerando gráfico de exclusão: {resultado['audio']}")
            gerar_espectrograma(resultado["path"], resultado["audio"])
        
        # Removemos o objeto 'path' antes de salvar no CSV
        if "path" in resultado: del resultado["path"]
        registros.append(resultado)
        
    df = pd.DataFrame(registros)
    df.to_csv(REPORT_PATH, index=False, encoding='utf-8-sig')
    
    total = len(df)
    incluidos = len(df[df['status'] == 'INCLUÍDO'])
    print(f"\n--- RELATÓRIO FINAL ---")
    print(f"Total: {total} | Aprovados: {incluidos} ({(incluidos/total)*100:.1f}%)")
    print(f"Descartados: {total - incluidos}")
    print(f"Gráficos de inspeção em: {DEBUG_PLOT_DIR}")

if __name__ == "__main__":
    executar_processamento()