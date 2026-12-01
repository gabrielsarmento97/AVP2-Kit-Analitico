# Checklist de verificação estatística

Roteiro aplicado a **cada resposta** antes de ela ir para o relatório e o pitch. Rubrica: "a conclusão decorre dos dados, e as limitações são reconhecidas" e "a ferramenta certa para o tipo de variável e para a pergunta".

**Legenda:** 🤖 o Kit já confere ou mostra (só confirme) · 👤 só uma pessoa consegue julgar

---

## A. Antes de calcular: a pergunta

- [ ] 👤 **O que exatamente a pergunta pede?** Contagem, distribuição, comparação entre grupos, evolução no tempo ou relação entre variáveis?
- [ ] 👤 **Qual é a unidade?** "Quantos acidentes" → visão **acidentes**; "quantas vítimas/pessoas" → **pessoas**; "frota/veículos" → **veículos**.
- [ ] 👤 **O recorte bate com a pergunta?** Ano, UF, BR. Para vítimas: filtro **só vítimas** (sem testemunhas).
- [ ] 👤 **Comparando anos com causa ou tipo de acidente?** Use `causa_grupo` / `tipo_grupo`. Os rótulos mudaram em 2021 (TDE2, Bloco 5).

## B. Durante: a ferramenta

- [ ] 🤖 **A ferramenta serve para o tipo da variável?** O Kit só oferece as válidas (Aulas 05 a 08).
- [ ] 👤 **A ferramenta responde à pergunta?** Ex.: "quais causas priorizar" → Pareto; "perfil de idade" → classes + histograma; "comparar grupos" → cruzamento.
- [ ] 🤖 **Tabulação cruzada:** a base da Fr (linha, coluna ou total) é a que a pergunta compara? Compare sempre pelos **percentuais**.
- [ ] 🤖 **Variável do acidente numa visão de pessoas/veículos?** Se o Kit avisar, confirme se a pergunta é mesmo sobre pessoas/veículos.

## C. Depois: o resultado

- [ ] 🤖 **Unidade, n válido e ausentes estão declarados?** Vão junto do número no relatório.
- [ ] 🤖 **Distribuição assimétrica?** Reporte a **mediana junto da média** (Aula 07).
- [ ] 👤 **O número é plausível?** Ordem de grandeza: ~70 mil acidentes e ~5–6 mil óbitos por ano; idade média ~38 anos; frota ~10 anos.
- [ ] 👤 **Percentuais bem lidos?** Variação % ≠ ponto percentual; base pequena engana; publique o absoluto ao lado (Aula 04).
- [ ] 👤 **Arredondamento só na apresentação** e com o mesmo número de casas em toda a resposta (Aula 04).

## D. Antes de afirmar: a conclusão

- [ ] 👤 **A conclusão decorre dos dados mostrados?** Nada além do que a tabela/gráfico sustenta.
- [ ] 👤 **Sem causalidade:** a análise é descritiva. Diga "está associado a" / "concentra", nunca "causa".
- [ ] 👤 **Limitação dita:** ausentes relevantes, ruptura de 2021, variável do acidente contada por pessoa, dado secundário (registro da PRF) etc.
- [ ] 🤖 **Gráfico adequado,** com título, recorte, eixos com unidade, n e fonte.
- [ ] 👤 **Justificativa técnica copiada para o relatório** (o Kit imprime e salva no Excel, na aba "Justificativa").

---

## Frases de apoio (do TDE2)

- "A base é um censo dos acidentes registrados pela PRF de 2017 a 2025, tratada e validada: os totais de acidentes e óbitos coincidem com o Anuário oficial da PRF (diferença menor que 0,008%)."
- "Contamos sempre na unidade certa: a base tratada tem uma tabela por unidade (acidente, pessoa, veículo)."
- "Como a distribuição é assimétrica, apresentamos a mediana junto da média."
