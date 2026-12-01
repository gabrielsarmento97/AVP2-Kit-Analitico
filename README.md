# Kit Analítico — Base PRF 2017–2025

Ferramentas para responder, durante a Jornada de Dados (AVP2 de Estatística), perguntas sobre a base de acidentes da PRF já tratada no TDE2. O Kit não descobre a base: **consulta** a base limpa com as técnicas das Aulas 05 a 08.

---

## 1. Montar o ambiente (uma vez por máquina, com internet)

Na pasta `Kit_Analítico/`:

**Linux / macOS:**

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

**Windows (PowerShell ou Prompt de Comando):**

```bat
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
```

- O primeiro comando **cria** o ambiente virtual na pasta `.venv/`.
- O segundo instala nele as bibliotecas do `requirements.txt`, com versões fixas, para toda a equipe usar as mesmas.
- Nenhum dos dois **ativa** o ambiente (ver a seção 2).
- O `.venv/` não vai para o git: o `requirements.txt` é a receita para recriá-lo.

Faça isso **antes do dia**: se a máquina do evento não tiver internet, o ambiente precisa já estar pronto.

---

## 2. Usar o ambiente

Há duas formas, e qualquer uma serve.

**a) Ativar** (vale só para o terminal aberto; repita a cada terminal novo):

```bash
source .venv/bin/activate     # o prompt passa a mostrar (.venv)
python __main__.py
deactivate                    # para sair do ambiente
```

No Windows, a ativação é `.venv\Scripts\activate` (PowerShell: `.venv\Scripts\Activate.ps1`).

**b) Chamar pelo caminho completo** (funciona sempre, mesmo sem ativar):

```bash
.venv/bin/python __main__.py          # Linux / macOS
.venv\Scripts\python __main__.py      # Windows
```

> No dia, prefira a forma **b**: não depende de ninguém lembrar de ativar.

Para conferir qual Python está em uso: `which python` deve apontar para `.../Kit_Analítico/.venv/bin/python`.

---

## 3. Fluxo de uma resposta

```
pergunta revelada
   → escolher a visão (acidente, pessoa ou veículo)
   → filtrar o recorte (ano, UF, BR…)
   → aplicar a ferramenta da Aula adequada ao tipo da variável
   → sai: tabela + gráfico + justificativa técnica
   → vai para o relatório-resposta, o painel e o pitch
```

### Abrir o menu

```bash
.venv/bin/python __main__.py          # Windows: .venv\Scripts\python __main__.py
```

A primeira carga de cada visão leva de 5 a 25 segundos; depois fica em memória até sair.

```
 1. Escolher visão (acidentes / pessoas / veículos)
 2. Definir filtro (ano, UF, BR, só vítimas)
 3. Contagem
 4. Distribuição de frequência simples
 5. Distribuição de frequência em classes
 6. Tabulação cruzada
 7. Medidas de tendência central (média, mediana, moda)
 8. Medidas de dispersão (amplitude, desvio padrão, CV, outliers)
 9. Resumo completo de uma variável
 0. Sair
```

### Passo a passo de uma pergunta

1. **Visão (opção 1)** pela unidade da pergunta: "quantos acidentes…" → acidentes; "quantas vítimas…" → pessoas; "frota…" → veículos.
2. **Filtro (opção 2)**: ano (`2024`, `2023,2024` ou `2020-2025`), UF (`MG` ou `MG,SP`), BR (`116`). Para vítimas, marque **só vítimas** (exclui testemunhas). Os filtros se acumulam; "Limpar" zera.
3. **Ferramenta (opções 3 a 9)**: a lista de variáveis mostra **só as válidas** para a ferramenta (ex.: dispersão só lista quantitativas).
4. **Leia o resultado**: tabela/medidas, unidade, n válido, ausentes, avisos (⚠) e a **justificativa técnica**, pronta para o relatório.
5. **Depois do resultado**: gerar gráfico (só os adequados aparecem; Enter = recomendado) e/ou salvar em Excel. 0 volta ao menu.

### Validações embutidas

| Situação | O que o Kit faz |
| --- | --- |
| Média, mediana ou dispersão de variável qualitativa | não oferece; na tendência central, mostra só a moda e explica (Aula 07) |
| Classes de variável qualitativa / tabela simples de contínua | não oferece; indica a ferramenta certa (Aula 05) |
| Cruzamento quanti × quanti | não monta tabela de frequência; indica o gráfico de dispersão (Aula 06) |
| Cruzamento com categorias demais (ex.: município) | recusa e pede para filtrar |
| Ano, UF ou BR inexistente / recorte vazio | recusa e mantém o filtro anterior |
| Variável do acidente na visão de pessoas ou veículos | avisa que cada acidente pesa pelo nº de pessoas/veículos |
| Distribuição assimétrica | avisa para reportar a mediana junto da média |
| Opção digitada errada ou erro inesperado | mensagem e pergunta de novo; o programa não fecha |

### Saídas

- Gráficos: `graficos/AAAAMMDD_HHMMSS_<gráfico>_<variáveis>.png`
- Tabelas: `tabelas/AAAAMMDD_HHMMSS_<ferramenta>_<variáveis>.xlsx` (abas: Resumo, Tabela, Percentual/Por categoria, Medidas, Justificativa)

As saídas não vão para o git (são resultados, não código).

### Alternativa: o painel no navegador (Streamlit)

As mesmas ferramentas e validações do menu, numa página com filtros e o gráfico ao lado da tabela. Bom para explorar e para mostrar à banca. O menu de terminal continua sendo o **plano B**.

```bash
.venv/bin/streamlit run app.py          # Windows: .venv\Scripts\streamlit run app.py
```

Abre sozinho no navegador (endereço `http://localhost:8501`). Para encerrar: `Ctrl+C` no terminal. A primeira carga leva até ~30 s.

| Onde | O que fazer |
| --- | --- |
| Lateral | visão (acidentes / pessoas / veículos) e filtros: ano, UF, BR, só vítimas (vários valores ao mesmo tempo) |
| Topo | casos no recorte e o aviso das testemunhas na visão de pessoas |
| Ferramenta | as mesmas 9 opções do menu; os seletores de variável mostram só as válidas |
| Resultado | tabela/medidas, avisos, justificativa técnica e o gráfico (só os adequados; o primeiro é o recomendado) |
| Downloads | **Baixar gráfico (PNG)** e **Baixar tabela e justificativa (Excel)**: vão para a pasta de downloads do navegador |

O envio de estatísticas de uso do Streamlit está desligado em `.streamlit/config.toml`.

---

## 4. Onde está cada coisa

| Caminho | Conteúdo |
| --- | --- |
| `README.md` | este guia de uso |
| `dicionario_dados.md` | variáveis, tipos, domínios, volumetria, regras de uso e armadilhas da base limpa |
| `base_e_kit.md` | quais CSVs da base limpa o Kit lê, como viram as três visões e quais servem só para validação |
| `requirements.txt` | bibliotecas e versões do ambiente |
| `desc_bibliotecas.md` | para que serve cada biblioteca externa do ambiente |
| `checklist.md` | checklist de verificação aplicado a cada resposta |
| `protocolo_pitch.md` | papéis da equipe, linha do tempo do dia, estrutura do pitch e modelo do relatório |
| `__main__.py` | menu interativo: conversa com o usuário e chama as peças |
| `app.py` | painel no navegador (Streamlit) sobre as mesmas peças |
| `.streamlit/config.toml` | configuração do painel (sem envio de estatísticas de uso) |
| `bibliotecas/` | peças do Kit (cálculo; não sabem nada do menu nem do painel) |
| `bibliotecas/exportar.py` | exportação de um resultado para Excel (arquivo ou download) |
| `bibliotecas/variaveis.py` | tipo estatístico de cada variável (Aula 02): fonte única usada por todas as peças |
| `bibliotecas/comum.py` | erro amigável (ErroKit), resultado padrão e números no formato brasileiro |
| `bibliotecas/base.py` | carga da base e as três visões (acidentes, pessoas, veículos), com filtros |
| `bibliotecas/frequencia.py` | contagens e distribuições simples e em classes (Aula 05) |
| `bibliotecas/cruzamento.py` | tabulação cruzada quali × quali, quali × quanti e quanti × quanti (Aula 06) |
| `bibliotecas/medidas.py` | tendência central, dispersão e resumo (Aulas 07 e 08) |
| `bibliotecas/graficos.py` | gráficos compatíveis com cada resultado (Aula 06) |
| `graficos/` | gráficos gerados (PNG) |
| `tabelas/` | tabelas exportadas (xlsx) |
| `CLAUDE.md` | instruções de desenvolvimento para o assistente (não é guia de uso) |

A base limpa fica fora do Kit, em `../Base_tratada/dados_revisados/` (gerada por `../Base_tratada/tratar_prf.py`).

---

## 5. Versionamento

O Kit é um repositório git local. Cada mudança vira um commit próprio, então dá para voltar a qualquer versão anterior:

```bash
git log --oneline          # lista os commits
git revert <commit>        # desfaz um commit específico, criando um novo
```
