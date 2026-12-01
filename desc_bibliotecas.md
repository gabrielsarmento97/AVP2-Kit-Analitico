# Bibliotecas do Kit Analítico

Para que serve cada biblioteca externa instalada no `.venv` (versões em `requirements.txt`).

> Não confundir com a pasta `bibliotecas/`, que guarda os **nossos** scripts (`variaveis.py`, `base.py`…). Este arquivo trata das bibliotecas **externas**, instaladas com `pip`.

| Biblioteca | Versão | Para que serve no Kit | Onde entra | Exemplo no dia |
| --- | --- | --- | --- | --- |
| **pandas** | 3.1.2 | Ler as tabelas da base limpa, juntar, filtrar e contar. É o "motor" de dados do Kit | `base.py` (carga e visões); `frequencia.py`, `cruzamento.py`, `medidas.py` (contagens, tabelas, média, mediana) | ler `pessoas.csv`, filtrar 2024 e MG, contar vítimas por `estado_fisico` |
| **numpy** | 2.5.5 | Cálculo numérico por baixo do pandas; usada direto só em contas pontuais | dependência do pandas e do matplotlib; `frequencia.py` ($k = \sqrt{n}$, arredondar $h$ para cima) | definir as classes de idade de uma distribuição em classes |
| **matplotlib** | 3.11.2 | Gerar os gráficos de apresentação em PNG | `graficos.py` | histograma da idade das vítimas salvo em `graficos/` para os slides |
| **openpyxl** | 3.1.5 | Gravar tabelas em `.xlsx`, para colar no relatório ou abrir no Excel; o pandas a usa por baixo quando salva em Excel | saída das tabelas de `frequencia.py`, `cruzamento.py` e `medidas.py` | tabela de frequência de causas exportada para o relatório-resposta |
| **streamlit** | 1.67.0 | Transformar o Kit numa página no navegador (painel com filtros, tabelas e gráficos), sem HTML nem JavaScript; instala junto o `pyarrow`, que o pandas passa a usar para texto (resultados conferidos: idênticos) | `app.py` | painel com filtro de ano e UF na lateral e o histograma ao lado da tabela, para mostrar à banca |
| **plotext** *(opcional)* | 6.1.0 | Desenhar um gráfico rápido no próprio terminal, só para conferir o resultado; não serve para apresentação | opção extra em `graficos.py` | olhar o formato da distribuição antes de gerar o PNG final |

## Em resumo

```
pandas (+ numpy)  → lê a base e calcula
matplotlib        → desenha o que vai para o painel e o pitch
openpyxl          → leva as tabelas para o relatório
streamlit         → painel no navegador (front-end)
plotext           → conferência rápida no terminal (opcional)
```

## Por que não há biblioteca estatística extra

Todas as ferramentas das Aulas 05 a 08 (distribuições de frequência, tabulação cruzada, média, mediana, moda, amplitude, desvio padrão, CV, outliers) são feitas com **pandas**. Bibliotecas como `scipy` ou `statsmodels` servem para estatística inferencial (testes de hipótese, regressão), que não faz parte da matéria: a base é um censo e a análise é descritiva.

## Adicionar uma biblioteca nova

1. Instalar no ambiente: `.venv/bin/pip install nome==versão`.
2. Acrescentar a linha `nome==versão` no `requirements.txt`.
3. Acrescentar uma linha na tabela acima.
4. Commitar os dois arquivos juntos.
