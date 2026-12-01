# CLAUDE.md — Kit Analítico

Contexto geral do projeto (AVP2, base PRF, TDE2, pendências): `../CLAUDE.md`. Uso do Kit: `README.md`.

## Paradigma: POO (Programação Orientada a Objetos)
Organizar o código em torno de objetos com responsabilidades bem definidas, favorecendo confiabilidade, manutenibilidade, extensibilidade e reutilização:
- Separar o acesso aos dados, os cálculos estatísticos e a geração e exportação de gráficos.
- Não criar classes desnecessárias (hoje: `BasePRF`, que guarda a base carregada; `Sessao` no menu; dataclasses `Variavel` e `Resultado`). O resto são funções.

## Princípio: KISS (Keep It Simple, Stupid)
O código será consultado e adaptado às pressas no dia do evento, então a simplicidade vem antes da elegância:
- Prefira funções e classes pequenas e diretas; sem heranças, interfaces abstratas ou padrões de projeto sem necessidade concreta.
- Não implemente o que nenhuma pergunta plausível exige agora.
- Parametrize as funções por variável e recorte (ano, UF, BR...) para responder perguntas novas sem reescrever código.
- A carga e o tratamento da base existem em um único lugar e são reutilizados por todas as análises.

## Estrutura do projeto
| Caminho | Papel |
| --- | --- |
| `app.py` | painel no navegador (Streamlit) — interface **principal** |
| `__main__.py` | menu interativo no terminal — **plano B** (decidido manter) |
| `bibliotecas/variaveis.py` | **fonte única** do tipo estatístico de cada variável (nominal, ordinal, discreta, contínua, tempo, indicador), rótulo, unidade, tabela de origem e ordem das ordinais |
| `bibliotecas/comum.py` | `ErroKit` (erro amigável), `Resultado` (saída padrão), formatação pt-BR |
| `bibliotecas/base.py` | `BasePRF`: lê `../Base_tratada/dados_revisados/`, converte tipos, monta as visões acidentes/pessoas/veículos com junções validadas; filtros ano/UF/BR/vítimas; `aviso_unidade` |
| `bibliotecas/frequencia.py` | contagens; distribuição simples e em classes (k = √n limitado a 5–20; h arredondado para cima) |
| `bibliotecas/cruzamento.py` | tabulação cruzada quali×quali, quali×quanti (classes + resumo por categoria), quanti×quanti (pares) |
| `bibliotecas/medidas.py` | tendência central, dispersão (populacional, ÷N) e resumo (quartis pelo método da Aula 06) |
| `bibliotecas/graficos.py` | `opcoes(res)` lista só os gráficos compatíveis (o recomendado primeiro); `gerar()` salva PNG |
| `bibliotecas/exportar.py` | Excel do resultado (arquivo ou buffer de download) |
| `graficos/`, `tabelas/` | saídas geradas (ignoradas pelo git) |
| docs | `README.md`, `dicionario_dados.md`, `base_e_kit.md`, `desc_bibliotecas.md`, `checklist.md`, `protocolo_pitch.md` |

As peças de `bibliotecas/` **não sabem nada** de menu ou painel: as duas interfaces chamam as mesmas funções, então as validações e os resultados são idênticos nelas. Toda função de análise devolve um `Resultado` com tabela/medidas, unidade, n válido, ausentes, avisos e justificativa técnica.

## Convenções de código
- Comentar o código onde for necessário para facilitar a manutenção futura dos desenvolvedores.
- Erros de uso viram `ErroKit` com mensagem em português que diz o motivo e a alternativa; o menu e o painel mostram a mensagem e continuam.
- **Textos exibidos ao usuário não citam "Aula NN" nem "TDE2"** (justificativas, avisos, mensagens, rótulos, rodapé dos gráficos). Comentários e docstrings podem citar.
- Números no formato brasileiro só na apresentação (`comum.fmt`); cálculos com precisão total.
- Variável nova: cadastrar em `variaveis.py` (o mapa é conferido contra as colunas da base na carga).
- Dependência nova: instalar no `.venv`, fixar a versão no `requirements.txt` e registrar em `desc_bibliotecas.md`.

## Regras de trabalho (pedidas pelo usuário)
- **Um commit por mudança**, logo após a alteração, com mensagem descritiva em português. O usuário quer poder reverter qualquer commit isolado.
- **`git push` só quando o usuário pedir.**
- **Nunca apagar em massa** `graficos/` ou `tabelas/` (podem conter arquivos do usuário e não estão no git). Em testes, apagar só os arquivos que o próprio teste criou.
- Testar antes de commitar (ver abaixo) e conferir números contra a base quando mexer em cálculo.

## Como testar
Ambiente: `.venv/bin/python` (Windows: `.venv\Scripts\python`). Montagem do `.venv`: README, seção 1.

- **Bibliotecas:** chamar as funções direto, ex.:
  ```python
  from bibliotecas.base import BasePRF
  from bibliotecas import frequencia, medidas
  b = BasePRF(); p = b.visao("pessoas", vitimas=True)
  medidas.resumo(p, "idade", "pessoas")
  ```
  Referências para conferir: 632.716 acidentes, 1.509.580 pessoas, 1.191.476 veículos, 50.825 óbitos; idade das vítimas média 38,54 / mediana 37 / desvio 15,16; frota média 10,01 / mediana 9.
- **Painel:** `streamlit.testing.v1.AppTest.from_file("app.py", default_timeout=300).run()`, percorrendo as opções de `at.selectbox[0]` e conferindo `at.exception` vazio.
- **Menu:** enviar respostas por pipe, ex.: `printf '%s\n' 4 30 0 0 | .venv/bin/python __main__.py`, e procurar `Traceback`/`Erro inesperado` na saída.
- **Gráficos:** gerar via `graficos.gerar(res, i, "teste")` e apagar o PNG gerado em seguida.
