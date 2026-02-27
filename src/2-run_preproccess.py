from pathlib import Path
from utils.paths import RAW_AUDIOS_DIR, PROCESSED_DIR, TARGET_SR
from modules.pre_proccess.pre_proccess_pipeline import executar_pipeline

# --- CONFIGURAÇÕES DIRETAS ---
INPUT_DIR = Path(RAW_AUDIOS_DIR)    # pastas HC/ e PD/ (origem)
OUTPUT_DIR = Path(PROCESSED_DIR)    # destino
TARGET_SR = TARGET_SR
DURATION = 2.0  # Janela de 2 segundos conforme Shen et al. 2025


def preprocess_audio(file_path=INPUT_DIR, output_path=OUTPUT_DIR):
    info = executar_pipeline(file_path, output_path, TARGET_SR, DURATION)
    print(info)

def main():
    for label in ['HC_AH', 'PD_AH']:
        in_folder = INPUT_DIR / label
        out_folder = OUTPUT_DIR / label
        out_folder.mkdir(parents=True, exist_ok=True)

        print("in_folder:", in_folder) 
        print("out_folder:", out_folder) 
        print("out_folder criado:", out_folder.exists())
        
        files = list(in_folder.glob("*.wav"))
        print(f"\nProcessando {len(files)} arquivos na pasta {label}...")
        
        for f in files:
            try:
                preprocess_audio(f, out_folder / f.name)
                print(f"  [OK] {f.name}")
            except Exception as e:
                print(f"  [ERRO] {f.name}: {e}")

if __name__ == "__main__":
    main()