# CLAUDE.md — Kit Analítico

## Paradigma: POO (Programação Orientada a Objetos)
Organizar o código em torno de objetos com responsabilidades bem definidas, favorecendo confiabilidade, manutenibilidade, extensibilidade e reutilização:
- Separar o acesso aos dados, os cálculos estatísticos e a geração e exportação de gráficos.
- Não criar classes desnecessárias.

## Princípio: KISS (Keep It Simple, Stupid)
O código será consultado e adaptado às pressas no dia do evento, então a simplicidade vem antes da elegância:
- Prefira funções e classes pequenas e diretas; sem heranças, interfaces abstratas ou padrões de projeto sem necessidade concreta.
- Não implemente o que nenhuma pergunta plausível exige agora.
- Parametrize as funções por variável e recorte (ano, UF, BR...) para responder perguntas novas sem reescrever código.
- A carga e o tratamento da base existem em um único lugar e são reutilizados por todas as análises.

## Estrutura do projeto
- `__main__.py` — indexador e executor centralizado de todos os scripts Python criados em `bibliotecas/` e importados de lá.
- `bibliotecas/` — scripts com as ferramentas ensinadas a partir da Aula 5 (ver `Estatística (Obsidian)/Material/`): distribuições de frequência, tabulações cruzadas, medidas de dispersão e medidas de tendência central.
- `graficos/` — saída dos gráficos gerados.

## Convenções de código
- Comentar o código onde for necessário para facilitar a manutenção futura dos desenvolvedores.
