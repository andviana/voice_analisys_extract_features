import librosa
import pandas as pd
import numpy as np
from pathlib import Path
from tqdm import tqdm

# Importando os métodos de otimização do pacote dp_voice_features_3p5
from modules.extract_features.tsallis_q_extensivity import estimate_q_extensivity
from modules.extract_features.tsallis_q_qgaussian_fit import estimate_q_from_amplitude_qgaussian
from modules.extract_features.tsallis_q_gridsearch import grid_search_q
from modules.extract_features.tsallis_amplitude_hist import amplitude_histogram_distribution

def otimizar_q_por_grupo(pasta_hc: str, pasta_pd: str, arquivo_saida: str):
    """
    Executa a otimização de q para dois grupos de áudios.
    1. Calcula q individual por arquivo (Extensividade e q-Gaussian Fit).
    2. Calcula q global do dataset (Grid Search por separação de t-stat).
    """
    pastas = {"HC": Path(pasta_hc), "PD": Path(pasta_pd)}
    resultados_individuais = []
    
    # Dicionários para armazenar histogramas para o Grid Search
    histogramas = {"HC": [], "PD": []}

    print("--- Iniciando Processamento de Otimização ---")

    for rotulo, pasta in pastas.items():
        arquivos = list(pasta.glob("*.wav"))
        print(f"\nProcessando grupo {rotulo} ({len(arquivos)} arquivos)...")
        
        for caminho in tqdm(arquivos):
            try:
                y, sr = librosa.load(caminho, sr=None)
                
                # 1. Estimativa por Extensividade (Linearidade de Sq)
                _, res_ext = estimate_q_extensivity(y)
                
                # 2. Estimativa por Ajuste q-Gaussiano
                _, res_gauss = estimate_q_from_amplitude_qgaussian(y)
                
                # 3. Extrair histograma para o Grid Search posterior
                p = amplitude_histogram_distribution(y)
                histogramas[rotulo].append(p)
                
                # Consolidar dados do arquivo
                dado = {
                    "file_name": caminho.name,
                    "group": rotulo,
                    **res_ext,
                    **res_gauss
                }
                resultados_individuais.append(dado)
                
            except Exception as e:
                print(f"Erro em {caminho.name}: {e}")

    # Salvar resultados individuais (por arquivo)
    df_individuais = pd.DataFrame(resultados_individuais)
    df_individuais.to_csv(arquivo_saida, index=False)
    print(f"\n[OK] Resultados individuais salvos em: {arquivo_saida}")

    # 4. Executar Grid Search Global (Maximizar separação HC vs PD)
    print("\nExecutando Grid Search Global (HC vs PD)...")
    p_hc = np.array(histogramas["HC"])
    p_pd = np.array(histogramas["PD"])
    
    if p_hc.size > 0 and p_pd.size > 0:
        res_grid_obj, res_grid_dict = grid_search_q(p_hc, p_pd)
        
        print("\n" + "="*40)
        print("RESULTADOS DA OTIMIZAÇÃO GLOBAL")
        print("="*40)
        print(f"Valor de q ótimo (Grid Search): {res_grid_dict['q_grid_opt']:.4f}")
        print(f"Score de separação (t-stat): {res_grid_dict['q_grid_score_opt']:.4f}")
        print(f"Média de q (Extensividade): {df_individuais['q_ext_hat'].mean():.4f}")
        print(f"Média de q (q-Gaussian Fit): {df_individuais['q_qgauss_hat'].mean():.4f}")
        print("="*40)
    else:
        print("[ERRO] Histogramas insuficientes para Grid Search.")

if __name__ == "__main__":
    # Configure os caminhos das suas pastas aqui
    PASTA_HC = "./data/raw_audios/HC_AH/"
    PASTA_PD = "./data/raw_audios/PD_AH/"
    SAIDA_CSV = "./data/features/otimizacao_q_resultados.csv"
    
    otimizar_q_por_grupo(PASTA_HC, PASTA_PD, SAIDA_CSV)