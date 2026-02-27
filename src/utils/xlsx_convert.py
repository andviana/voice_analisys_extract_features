import pandas as pd

# 1. Ler o arquivo CSV
df = pd.read_csv('./data/features/PD_AH/dataset_voz_completo.csv', sep=',')

# 2. Exibir as primeiras linhas
print("Dados carregados com sucesso:")
print(df.head())

# 3. Salvar em formato Excel (.xlsx)
# O parâmetro 'index=False' evita que o Pandas crie uma coluna extra com os números das linhas
df.to_excel('resultado_convertido.xlsx', index=False)

print("\nArquivo Excel gerado com sucesso!")