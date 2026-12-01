# Como o Kit usa a base limpa

Relação entre os arquivos CSV da base limpa e o Kit: quais o Kit lê, como eles são combinados e quais servem só para validação.

---

## 1. Onde fica a base

O Kit lê a base limpa em `../Base_tratada/dados_revisados/` (a pasta `Base_tratada` precisa ficar **ao lado** da pasta `Kit_Analítico`). Quem lê os arquivos é **só** `bibliotecas/base.py`; todas as outras peças recebem os dados prontos dele.

A base limpa é gerada por `Base_tratada/tratar_prf.py` a partir dos CSVs originais da PRF (ver `Base_tratada/LEIA-ME.md`). O Kit **não altera** nenhum desses arquivos: só lê.

---

## 2. Os nove arquivos de `dados_revisados/`

| Arquivo | Uma linha por | O Kit lê? | Papel |
| --- | --- | :---: | --- |
| `acidentes.csv` | acidente | ✅ | unidade de análise: acidente |
| `pessoas.csv` | pessoa | ✅ | unidade de análise: pessoa |
| `veiculos.csv` | veículo | ✅ | unidade de análise: veículo |
| `causas_acidente.csv` | causa de um acidente | ✅ | fornece a **causa principal** e o seu grupo (G01–G16) |
| `tipos_acidente.csv` | tipo de um acidente | ✅ | fornece o **tipo principal** (menor ordem) e o seu grupo (T00–T16) |
| `envolvimentos.csv` | vínculo acidente–pessoa–veículo | ✅ | **liga** pessoas e veículos ao acidente |
| `validacao_por_ano.csv` | ano (+ "Total") | ❌ | **validação**: contagens do diagnóstico e estatísticas antes/depois da limpeza |
| `manifesto_fontes.csv` | arquivo original | ❌ | **validação**: assinatura (SHA-256) da versão dos CSVs da PRF usados |
| `equivalencias_tipos.csv` | rótulo de tipo | ❌ | **documentação**: de-para dos tipos; o resultado já está em `tipos_acidente.csv` |

Fora dessa pasta, `Base_tratada/equivalencias_causas.csv` (de-para das causas) também **não é lido pelo Kit**: é entrada da limpeza, e o resultado já está em `causas_acidente.csv`.

---

## 3. Como os seis arquivos viram as três visões

O Kit não entrega os arquivos soltos: ele os combina em **três visões**, cada uma com **uma linha por caso de uma única unidade**.

```
causas_acidente ──(só a causa principal)──┐
tipos_acidente ───(só o tipo de menor ordem)──┤
                                             ▼
                                   acidentes  ──────────────▶  visão ACIDENTES
                                        │                     (1 linha por acidente)
                    envolvimentos ──────┤
                     (quem estava em    │
                      qual acidente     ├──▶ pessoas  + dados do acidente
                      e veículo)        │             + tipo do veículo  ──▶  visão PESSOAS
                                        │                                     (1 linha por pessoa)
                                        └──▶ veiculos + dados do acidente ──▶  visão VEÍCULOS
                                                                              (1 linha por veículo)
```

### O que cada visão traz

| Visão | Base | O que vem junto | De onde vem |
| --- | --- | --- | --- |
| **acidentes** | `acidentes.csv` | causa principal, grupo de causa, tipo principal, grupo de tipo | `causas_acidente.csv`, `tipos_acidente.csv` |
| **pessoas** | `pessoas.csv` | todos os dados do acidente da pessoa (ano, UF, BR, data, horário, classificação, causa, tipo…) e o tipo do veículo em que estava | `envolvimentos.csv` → visão acidentes; `veiculos.csv` |
| **veículos** | `veiculos.csv` | todos os dados do acidente do veículo | `envolvimentos.csv` → visão acidentes |

É por isso que os filtros de **ano, UF e BR** funcionam nas visões de pessoas e veículos: essas informações são do acidente e chegam pelo `envolvimentos.csv`.

---

## 4. As regras das junções

| Regra | Por quê |
| --- | --- |
| Toda junção usa o **ano** junto com o identificador | os identificadores só são únicos dentro de cada ano |
| A informação vai sempre do **acidente** para a **pessoa/veículo**, nunca o contrário | cada pessoa e cada veículo pertence a um único acidente; o contrário duplicaria linhas (um ônibus viraria dezenas de linhas) |
| O pandas confere cada junção (`validate="one_to_one"` ou `"many_to_one"`, conforme o caso) e o Kit confere o total de linhas ao final | se uma junção duplicar linhas, a carga **para com erro**, em vez de devolver números inflados |
| Uma causa e um tipo por acidente: a **principal** e o de **menor ordem** | é o que a maioria das perguntas pede e é estável ao longo dos anos (ver o Bloco 5 do TDE2) |

---

## 5. O que o Kit (ainda) não usa

- **Todas as causas de cada acidente**, e não só a principal. Uma pergunta como "em quantos acidentes o álcool aparece entre as causas, mesmo não sendo a principal?" exigiria usar `causas_acidente.csv` inteiro. Hoje o Kit não faz isso.
- **A sequência completa de tipos** de cada acidente (só o tipo principal entra).
- As colunas `*_original`, de auditoria e os identificadores: não fazem parte do mapa de tipos (`bibliotecas/variaveis.py`).

---

## 6. Resumo

```
Kit lê 6 arquivos  →  monta 3 visões (acidente, pessoa, veículo)  →  todas as análises
3 arquivos ficam de fora: validação (2) e documentação (1)
```
