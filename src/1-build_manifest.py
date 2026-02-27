import csv
import pandas as pd
from pathlib import Path
from utils.paths import RAW_AUDIOS_DIR, META_DIR

def main():
    # 1. Configuração de Caminhos
    META_DIR.mkdir(parents=True, exist_ok=True)
    manifest_path = META_DIR / "manifest.csv"
    demographics_path = META_DIR / "Demographics_age_sex.xlsx"

    # 2. Carregar Dados Demográficos (Excel)
    try:
        # Lendo arquivo Excel - pd.read_excel lida com a codificação binária do xlsx
        df_demo = pd.read_excel(demographics_path)
        
        # Limpeza de colunas para evitar erros de digitação
        df_demo.columns = df_demo.columns.str.strip()
        
        # Mapeamento: {Sample_ID: (Age, Sex, Label)}
        # O Label original pode ser 'HC' ou 'PwPD' 
        demo_map = {
            str(row['Sample ID']).strip(): {
                "age": row['Age'],
                "sex": row['Sex'],
                "original_label": row['Label']
            }
            for _, row in df_demo.iterrows()
        }
        print(f"[INFO] {len(demo_map)} registros demográficos carregados do Excel.")
    except Exception as e:
        print(f"[ERROR] Falha ao ler arquivo Excel: {e}")
        return

    # 3. Mapeamento de Pastas (Estrutura física dos arquivos)
    groups_folders = {
        "HC": RAW_AUDIOS_DIR / "HC_AH",
        "PD": RAW_AUDIOS_DIR / "PD_AH",
    }

    rows = []
    for group_key, folder in groups_folders.items():
        if not folder.exists():
            print(f"[WARN] Pasta não encontrada: {folder}")
            continue

        wavs = sorted(folder.rglob("*.wav"))
        for wav in wavs:
            recording_id = wav.stem
            
            # Busca metadados no dicionário criado a partir do Excel
            meta = demo_map.get(recording_id)
            
            if meta:
                age = meta["age"]
                sex = meta["sex"]
            else:
                age, sex = "N/A", "N/A"
                print(f"[WARN] Sem metadados para: {recording_id}")

            rows.append({
                "participant_id": recording_id.split('_')[1] if "_" in recording_id else recording_id,
                "recording_id": recording_id,
                "group": group_key, # Padroniza como HC ou PD para o modelo
                "age": age,
                "sex": sex,
                "wav_path": str(wav.as_posix()),
                "sampling_rate": 48000 # Protocolo Samson Q2U
            })

    # 4. Salvar Manifesto para Processamento de Features
    if not rows:
        raise RuntimeError("Nenhum .wav processado. Verifique os caminhos.")

    fieldnames = ["participant_id", "recording_id", "group", "age", "sex", "wav_path", "sampling_rate"]
    with open(manifest_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    print(f"[SUCCESS] Manifesto gerado com {len(rows)} linhas em: {manifest_path}")

if __name__ == "__main__":
    main()