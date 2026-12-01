# Kit Analítico — Base PRF 2017–2025

Ferramentas para responder, durante a Jornada de Dados (AVP2 de Estatística), perguntas sobre a base de acidentes da PRF já tratada no TDE2. O Kit não descobre a base: **consulta** a base limpa com as técnicas das Aulas 05 a 08.

---

## 1. Montar o ambiente (uma vez por máquina, com internet)

Na pasta `Kit_Analítico/`:

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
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

**b) Chamar pelo caminho completo** (funciona sempre, mesmo sem ativar):

```bash
.venv/bin/python __main__.py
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

*(Esta seção será completada com os comandos de cada peça, conforme forem criadas.)*

---

## 4. Onde está cada coisa

| Caminho | Conteúdo |
| --- | --- |
| `README.md` | este guia de uso |
| `dicionario_dados.md` | variáveis, tipos, domínios, volumetria, regras de uso e armadilhas da base limpa |
| `requirements.txt` | bibliotecas e versões do ambiente |
| `desc_bibliotecas.md` | para que serve cada biblioteca externa do ambiente |
| `__main__.py` | ponto de entrada: lista e executa as análises |
| `bibliotecas/` | peças do Kit |
| `bibliotecas/variaveis.py` | tipo estatístico de cada variável (Aula 02): fonte única usada por todas as peças |
| `graficos/` | gráficos gerados (PNG) |
| `CLAUDE.md` | instruções de desenvolvimento para o assistente (não é guia de uso) |

A base limpa fica fora do Kit, em `../Base_tratada/dados_revisados/` (gerada por `../Base_tratada/tratar_prf.py`).

---

## 5. Versionamento

O Kit é um repositório git local. Cada mudança vira um commit próprio, então dá para voltar a qualquer versão anterior:

```bash
git log --oneline          # lista os commits
git revert <commit>        # desfaz um commit específico, criando um novo
```
