# Dicionário de Dados — Base PRF tratada (2017–2025)

Componente do Kit Analítico: variáveis, tipos, escalas, domínios válidos e volumetria da base limpa.

| Item | Valor |
| --- | --- |
| Base | Acidentes da PRF, modalidade "agrupados por pessoa — todas as causas e tipos", 2017 a 2025 |
| Onde está | `Base_tratada/dados_revisados/` |
| Como foi gerada | `Base_tratada/tratar_prf.py` (reproduzível; ver `Base_tratada/LEIA-ME.md`) |
| Versão dos originais | hashes SHA-256 em `dados_revisados/manifesto_fontes.csv` |
| Formato | CSV em UTF-8, separador `;`, ponto decimal, **campo vazio = ausente** |
| Natureza dos dados | censo dos acidentes registrados (não é amostra); dados **secundários** (coletados pela PRF) |
| Descrições oficiais | Dicionário de Variáveis da PRF (set. 2017), em `dados_originais/` |

Os tipos de variável seguem a Aula 02 (qualitativa nominal/ordinal, quantitativa discreta/contínua). Todas as contagens deste documento foram medidas na base tratada.

---

## 1. Volumetria

### Tabelas

| Arquivo | Uma linha por | Chave | Linhas |
| --- | --- | --- | ---: |
| `acidentes.csv` | acidente | `ano` + `id` | 632.716 |
| `pessoas.csv` | pessoa envolvida | `ano` + `pesid` | 1.509.580 |
| `veiculos.csv` | veículo (inclui reboques) | `ano` + `id_veiculo` | 1.191.476 |
| `envolvimentos.csv` | vínculo acidente–pessoa–veículo | `ano` + `id` + `pesid` + `id_veiculo` | 1.654.208 |
| `causas_acidente.csv` | causa de um acidente | `ano` + `id` + causa | 861.348 |
| `tipos_acidente.csv` | tipo de um acidente | `ano` + `id` + `ordem_tipo_acidente` | 966.980 |
| `validacao_por_ano.csv` | ano (+ linha "Total") | `ano` | 10 |
| `manifesto_fontes.csv` | arquivo original | `ano` | 9 |
| `equivalencias_tipos.csv` | rótulo de tipo | `rotulo` | 22 |

### Por ano

| Ano | Acidentes | Pessoas | Veículos | Óbitos |
| --- | ---: | ---: | ---: | ---: |
| 2017 | 89.567 | 204.404 | 164.625 | 6.248 |
| 2018 | 69.333 | 164.889 | 129.497 | 5.274 |
| 2019 | 67.558 | 162.500 | 125.797 | 5.340 |
| 2020 | 63.586 | 147.764 | 118.358 | 5.292 |
| 2021 | 64.567 | 150.974 | 122.056 | 5.397 |
| 2022 | 64.607 | 155.387 | 122.182 | 5.441 |
| 2023 | 67.767 | 166.936 | 129.750 | 5.627 |
| 2024 | 73.202 | 179.247 | 139.694 | 6.163 |
| 2025 | 72.529 | 177.479 | 139.517 | 6.043 |
| **Total** | **632.716** | **1.509.580** | **1.191.476** | **50.825** |

---

## 2. Regras de uso

1. **Ler os identificadores como texto** (`id`, `pesid`, `id_veiculo`). Use `id_inteiro` só para ordenar.
2. **Toda junção inclui `ano`**: os identificadores só são únicos dentro do ano.
3. **Contar na tabela da unidade certa:** acidentes em `acidentes.csv`, vítimas e óbitos em `pessoas.csv`, frota em `veiculos.csv`. Depois de juntar tabelas, contar valores distintos da chave.
4. **Uma causa por acidente:** filtrar `causa_principal = Sim`. **Um tipo por acidente:** usar a menor `ordem_tipo_acidente`.
5. **Comparar anos:** usar os grupos `causa_grupo` (G01–G16) e `tipo_grupo` (T00–T16), não os rótulos.
6. **Campo vazio = ausente.** O motivo está na coluna `*_status_ausencia`:

| Código | Significado | O que fazer |
| --- | --- | --- |
| `NA_ESTRUTURAL` | o dado não existe para aquele caso (reboque sem condutor, pedestre sem veículo, testemunha sem idade) | tirar do denominador |
| `NA_DECLARADO` | registrado como "Não Informado" ou "Ignorado" | ausência real; informar o $n$ válido |
| `NA_OMISSAO` | deixou de ser preenchido | ausência real; informar o $n$ válido |
| `NA_INVALIDO` | o valor existia, mas era impossível (ex.: idade 2.016) | ausência real; o valor bruto está em `*_original` |

7. **Colunas `*_original`:** o valor exatamente como veio da PRF. Use só para auditoria, nunca na análise.
8. **Indicadores 0/1:** 1 = a condição ocorre. A soma da coluna é a contagem de casos.

---

## 3. Tipo de variável → ferramenta (Aulas 05 a 08)

| Tipo | Tabela | Medidas | Gráficos |
| --- | --- | --- | --- |
| Qualitativa nominal | distribuição simples ($f_i$, $f_i\%$) | moda (única medida possível) | colunas, barras, Pareto (setores não recomendado) |
| Qualitativa ordinal | distribuição simples na ordem das categorias ($F_i$ faz sentido) | moda | colunas, barras |
| Quantitativa discreta, poucos valores | distribuição simples | média, mediana, moda, desvio padrão, CV | colunas, box-plot |
| Quantitativa discreta, muitos valores, ou contínua | distribuição em classes ($k = \sqrt{n}$) | média, mediana, moda, desvio padrão, CV | histograma, ogiva, box-plot |
| Tempo (ano, data) | série por período | — | linhas (série temporal) |
| Indicador 0/1 | contagem e proporção | proporção | colunas |

| Cruzamento | Técnica |
| --- | --- |
| qualitativa × qualitativa | tabulação cruzada, Fr com base declarada (linha, coluna ou total) |
| qualitativa × quantitativa | quantitativa em classes por categoria; box-plots lado a lado |
| quantitativa × quantitativa | gráfico de dispersão |

Medidas de dispersão só se aplicam a quantitativas (Aula 08). Com valores extremos, reporte a mediana junto da média (Aula 07).

---

## 4. `acidentes.csv` — 632.716 acidentes, 76 colunas

### Variáveis de análise

| Variável | Descrição | Tipo | Unidade / formato | Domínio válido | Ausentes |
| --- | --- | --- | --- | --- | ---: |
| `ano` | ano do arquivo de origem | quantitativa discreta (tempo) | aaaa | 2017 a 2025 | 0 |
| `id` | identificador do acidente | identificador | texto | único por ano | 0 |
| `data_inversa` | data da ocorrência | tempo | AAAA-MM-DD | 2017-01-01 a 2025-12-31 | 0 |
| `dia_semana` | dia da semana | qualitativa ordinal | — | segunda-feira … domingo (7) | 0 |
| `horario` | horário da ocorrência | quantitativa contínua | hh:mm:ss | 00:00:00 a 23:59:00 | 0 |
| `uf` | unidade da federação do acidente | qualitativa nominal | sigla | 27 UFs | 0 |
| `br` | rodovia federal | qualitativa nominal (código numérico) | número da BR | 133 BRs (10 a 498) | 1.407 (0,22%) |
| `km` | quilômetro do acidente | quantitativa contínua | km | 0 a 1.470, dentro da extensão da BR na UF | 4.273 (0,68%) |
| `municipio` | município (maiúsculas, sem acento) | qualitativa nominal | texto | 2.156 municípios | 0 |
| `classificacao_acidente` | gravidade do acidente | qualitativa ordinal | — | Sem Vítimas < Com Vítimas Feridas < Com Vítimas Fatais | 1 |
| `fase_dia` | fase do dia | qualitativa ordinal | — | Amanhecer, Pleno dia, Anoitecer, Plena Noite | 0 |
| `sentido_via` | sentido da via | qualitativa nominal | — | Crescente, Decrescente | 1.407 (0,22%) |
| `condicao_metereologica` | condição do tempo | qualitativa nominal | — | 9 categorias (Céu Claro, Nublado, Chuva, Sol, Garoa/Chuvisco, Nevoeiro/Neblina, Vento, Granizo, Neve) | 8.948 (1,41%) |
| `tipo_pista` | quantidade de faixas | qualitativa ordinal | — | Simples < Dupla < Múltipla | 0 |
| `tracado_via` | traçado da via (multivalorado, termos ordenados) | qualitativa nominal | termos separados por `;` | 12 termos, 384 combinações | 0 |
| `uso_solo` | local urbano ou rural | qualitativa nominal | — | Sim = urbano; Não = rural | 0 |
| `latitude` | latitude do local | quantitativa contínua | graus decimais | −33,71 a 4,48 (dentro do Brasil) | 19 |
| `longitude` | longitude do local | quantitativa contínua | graus decimais | −72,67 a −32,41 (dentro do Brasil) | 19 |
| `regional` | superintendência regional da PRF | qualitativa nominal | SPRF-UF | 27 regionais | 33 |
| `delegacia` | delegacia da PRF | qualitativa nominal | DELnn-UF | 156 delegacias | 238 |
| `uop` | unidade operacional da PRF | qualitativa nominal | UOPnn-DELnn-UF | 414 unidades | 2.690 (0,43%) |

### Variáveis auxiliares

| Variável | Descrição | Domínio |
| --- | --- | --- |
| `id_inteiro` | `id` convertido para inteiro (para ordenar) | 8 a 799.436 |
| `id_notacao_cientifica` | 1 se o `id` veio em notação científica | 5 casos |
| `id_inteiro_colisao` | 1 se dois `id` diferentes viram o mesmo inteiro | 0 casos |
| `arquivo_linha_inicial` | primeira linha do acidente no CSV original | para citar exemplos |
| `linhas_fonte` | quantas linhas do CSV original o acidente ocupava | 1 a 2.100 |
| `municipio_chave` | município normalizado, para cruzar com outras bases | 2.156 valores |
| `codigo_municipio_ibge` | código IBGE do município | **vazio em 100%** (não preenchido nesta edição) |
| `km_final_snv` | km final da BR na UF, segundo o SNV/DNIT | 6 a 2.000; vazio quando não há BR |
| `coordenada_status` | situação da coordenada | `valida` 632.077; `baixa_precisao` 586; `longitude_360` 25; `invalida` 19; `sinal_invertido` 6; `escala_decimal` 3 |
| `condicao_metereologica_status_ausencia` | motivo da ausência do clima | `NA_DECLARADO` 8.948 |

### Indicadores de qualidade (0/1)

| Indicador | Significado (1 = …) | Casos |
| --- | --- | ---: |
| `envolvido_ausente` | acidente sem pessoa e sem veículo (id 288395 de 2020) | 1 |
| `classificacao_imputada` | classificação preenchida pela vítima mais grave | 9 |
| `fase_hora_inconsistente` | fase do dia incompatível com o horário (inequívoco) | 3.750 |
| `fase_transicao` | fase do dia diferente da esperada, em faixa de transição | 126.062 |
| `atropelamento_sem_pedestre` | atropelamento de pedestre sem pedestre cadastrado | 3.108 |
| `localizacao_incompleta` | br, km e sentido ausentes ao mesmo tempo | 1.407 |
| `km_zero` | km registrado como 0 (mantido) | 1.261 |
| `km_fora_extensao` | km acima da extensão da BR na UF (km tratado vira vazio); vazio quando não houve comparação | 2.866 |
| `km_validado_snv` | km comparado com o SNV | 631.309 |
| `coordenadas_divergentes` | coordenadas diferentes entre as linhas do mesmo acidente | 3 |
| `uf_regional_divergente` | UF da regional ≠ UF do acidente (circunscrição interestadual, não é erro) | 11.898 |
| `regional_fora_padrao` | regional fora do padrão SPRF-UF (vira vazio) | 7 |
| `uop_fora_padrao` | uop reescrita ou anulada pela padronização | 11.239 |
| `unidade_operacional_ausente` | regional, delegacia ou uop ausente | 2.690 |

### Traçado da via (0/1, um por termo)

Use estes indicadores em vez de `tracado_via`, que tem 384 combinações. Um acidente pode ter mais de um termo.

| Indicador | Casos | Indicador | Casos |
| --- | ---: | --- | ---: |
| `tem_reta` | 431.169 | `tem_rotatoria` | 14.916 |
| `tem_curva` | 119.966 | `tem_retorno_regulamentado` | 12.134 |
| `tem_declive` | 50.349 | `tem_em_obras` | 9.418 |
| `tem_aclive` | 39.488 | `tem_viaduto` | 8.014 |
| `tem_intersecao_de_vias` | 38.759 | `tem_ponte` | 5.653 |
| `tem_desvio_temporario` | 2.168 | `tem_tunel` | 306 |

### Colunas `*_original` (19)

`data_inversa_original`, `dia_semana_original`, `horario_original`, `uf_original`, `br_original`, `km_original`, `municipio_original`, `classificacao_acidente_original`, `fase_dia_original`, `sentido_via_original`, `condicao_metereologica_original`, `tipo_pista_original`, `tracado_via_original`, `uso_solo_original`, `latitude_original`, `longitude_original`, `regional_original`, `delegacia_original`, `uop_original`: o valor bruto da PRF (marcadores de ausência como texto, vírgula decimal etc.). **Não usar na análise.**

---

## 5. `pessoas.csv` — 1.509.580 pessoas, 24 colunas

| Variável | Descrição | Tipo | Unidade | Domínio válido | Ausentes |
| --- | --- | --- | --- | --- | ---: |
| `ano` | ano do acidente | quantitativa discreta (tempo) | aaaa | 2017 a 2025 | 0 |
| `pesid` | identificador da pessoa | identificador | texto | único por ano | 0 |
| `tipo_envolvido` | participação no acidente | qualitativa nominal | — | Condutor 1.046.849; Passageiro 401.842; Pedestre 31.209; Testemunha 29.322; Cavaleiro 357 | 1 |
| `estado_fisico` | gravidade da lesão | qualitativa ordinal | — | Ileso < Lesões Leves < Lesões Graves < Óbito | 93.885 (6,22%) |
| `idade` | idade da pessoa | quantitativa discreta | anos | 0 a 110 | 147.050 (9,74%) |
| `sexo` | sexo | qualitativa nominal | — | Masculino 1.066.235; Feminino 341.110 | 102.235 (6,77%) |
| `ilesos` | 1 se ileso | indicador 0/1 | — | 661.593 | 0 |
| `feridos_leves` | 1 se ferido leve | indicador 0/1 | — | 535.869 | 0 |
| `feridos_graves` | 1 se ferido grave | indicador 0/1 | — | 167.408 | 0 |
| `mortos` | 1 se morto | indicador 0/1 | — | **50.825** | 0 |

| Variável auxiliar | Descrição | Domínio |
| --- | --- | --- |
| `idade_status_ausencia` | motivo da idade vazia | `NA_OMISSAO` 115.065; `NA_ESTRUTURAL` 29.323 (testemunhas); `NA_INVALIDO` 2.662 |
| `idade_valida` | 1 = idade válida; 0 = inválida (anulada); vazio = não informada | 1.362.530 / 2.662 / 144.388 |
| `idade_menor_1` | 1 se idade 0 em não condutor (bebê; mantida) | 2.767 |
| `condutor_menor_14` | 1 se condutor com menos de 14 anos | 263 |
| `testemunha_com_obito` | 1 se registrada como testemunha e com óbito (papel tratado fica vazio) | 1 |
| `incluir_analise_vitimas` | 1 = entra em análises de vítimas (exclui testemunhas) | 1.480.258 |
| `incluir_perfil_envolvidos` | 1 = entra no perfil dos envolvidos (exclui testemunhas) | 1.480.258 |
| `sexo_status_ausencia` | motivo do sexo vazio | `NA_DECLARADO` 102.235 |
| `estado_fisico_status_ausencia` | motivo do estado físico vazio | `NA_DECLARADO` 93.885 |
| `situacao_veiculo` | vínculo com veículo | Vinculado 1.448.691; Sem veículo 60.889 (a pé: estrutural) |
| `idade_original`, `tipo_envolvido_original`, `sexo_original`, `estado_fisico_original` | valores brutos da PRF | não usar na análise |

---

## 6. `veiculos.csv` — 1.191.476 veículos, 12 colunas

| Variável | Descrição | Tipo | Unidade | Domínio válido | Ausentes |
| --- | --- | --- | --- | --- | ---: |
| `ano` | ano do acidente | quantitativa discreta (tempo) | aaaa | 2017 a 2025 | 0 |
| `id_veiculo` | identificador do veículo | identificador | texto | único por ano | 0 |
| `tipo_veiculo` | tipo do veículo (Art. 96 do CTB) | qualitativa nominal | — | 25 categorias; principais: Automóvel 417.056, Motocicleta 230.762, Semireboque 130.952, Caminhão-trator 109.067, Caminhonete 95.271, Caminhão 85.662 | 0 |
| `marca` | marca/modelo, sem segmento repetido | qualitativa nominal | MARCA/MODELO | 13.549 valores | 0* |
| `fabricante_padronizado` | fabricante extraído da marca, grafias unificadas | qualitativa nominal | — | 1.055 valores; principais: HONDA, VW, FIAT, MERCEDES-BENZ, FORD | 0* |
| `ano_fabricacao_veiculo` | ano de fabricação | quantitativa discreta | aaaa | 1950 até o ano do acidente | 79.947 (6,71%) |
| `idade_frota` | idade do veículo no acidente (ano − ano de fabricação) | quantitativa discreta | anos | 0 a 75 | 79.947 (6,71%) |

\* `marca` e `fabricante_padronizado` têm **64.621 veículos "Não Informado"** que **não** foram convertidos para vazio. Filtrar `fabricante_padronizado != "NÃO INFORMADO"` antes de analisar fabricante.

| Variável auxiliar | Descrição | Domínio |
| --- | --- | --- |
| `fab_valida` | 1 = ano válido; 0 = inválido (anulado); vazio = não se aplica (não motorizado) | 1.111.529 / 62.264 / 17.683 |
| `fab_status_ausencia` | motivo do ano vazio | `NA_INVALIDO` 62.264; `NA_ESTRUTURAL` 17.683 (bicicleta, carroça, carro de mão) |
| `pesid_status_ausencia` | motivo de o veículo não ter pessoa | `NA_ESTRUTURAL` 141.100 (reboques); `NA_OMISSAO` 3.527 |
| `marca_original`, `ano_fabricacao_veiculo_original` | valores brutos da PRF | não usar na análise |

---

## 7. `envolvimentos.csv` — 1.654.208 vínculos, 6 colunas

Liga acidentes, pessoas e veículos. Use para juntar `pessoas` e `veiculos` a `acidentes` (sempre com `ano`).

| Variável | Descrição | Ausentes |
| --- | --- | ---: |
| `ano`, `id` | acidente | 0 |
| `pesid` | pessoa (vazio = vínculo só com veículo) | 144.628 |
| `id_veiculo` | veículo (vazio = pessoa sem veículo) | 60.890 |
| `pesid_status_ausencia` | `NA_ESTRUTURAL` 141.100 (reboque); `NA_OMISSAO` 3.528 | — |
| `id_veiculo_status_ausencia` | `NA_ESTRUTURAL` 60.889 (a pé); `NA_OMISSAO` 1 | — |

---

## 8. `causas_acidente.csv` — 861.348 causas, 6 colunas

| Variável | Descrição | Tipo | Domínio |
| --- | --- | --- | --- |
| `ano`, `id` | acidente | — | — |
| `causa_acidente_original` | rótulo da PRF | qualitativa nominal | 92 rótulos (muda em 2021) |
| `causa_acidente_padronizada` | rótulo com grafias unificadas | qualitativa nominal | 89 rótulos |
| `causa_principal` | causa principal do acidente? | qualitativa nominal | Sim 632.716 (exatamente 1 por acidente); Não 228.632 |
| `causa_grupo` | grupo comparável entre 2017 e 2025 | qualitativa nominal | G01 a G16 |

### Grupos de causa (de `Base_tratada/equivalencias_causas.csv`)

Os nomes abaixo são descritivos, resumidos a partir dos rótulos de cada grupo.

| Grupo | Nome descritivo | Exemplos de rótulos | Causas |
| --- | --- | --- | ---: |
| G01 | Atenção e reação do condutor | Falta de Atenção à Condução; Reação tardia; Ausência de reação; Condutor usando celular | 292.499 |
| G02 | Velocidade | Velocidade Incompatível | 85.459 |
| G03 | Distância, manobras e ultrapassagem | Não guardar distância; Ultrapassagem Indevida; Mudança de faixa; Frear bruscamente | 115.171 |
| G04 | Álcool e substâncias (condutor) | Ingestão de álcool pelo condutor; Substâncias psicoativas | 57.866 |
| G05 | Condição física do condutor | Condutor Dormindo; Mal súbito | 35.502 |
| G06 | Desobediência às normas (condutor) | Conversão proibida; Retorno proibido; Avanço de semáforo; Racha | 72.156 |
| G07 | Pedestre | Entrada inopinada do pedestre; Pedestre andava na pista; Álcool pelo pedestre | 26.384 |
| G08 | Falhas mecânicas | Defeito Mecânico; Problema com o freio; Pneu; Suspensão | 51.897 |
| G09 | Iluminação e visibilidade | Restrição de Visibilidade; Iluminação deficiente; Farol baixo não acionado | 15.324 |
| G10 | Condições da via | Defeito na Via; Curva acentuada; Óleo ou areia na pista; Pavimento | 62.424 |
| G11 | Sinalização | Ausência de sinalização; Semáforo com defeito | 7.020 |
| G12 | Animais na pista | Animais na Pista | 14.464 |
| G13 | Fenômenos da natureza | Chuva; Neblina; Fumaça | 18.567 |
| G14 | Carga | Carga excessiva e/ou mal acondicionada | 4.517 |
| G15 | Agressão externa | Agressão Externa; Obstrução em tentativa de assalto | 1.166 |
| G16 | Saúde mental | Suicídio (presumido); Transtornos Mentais | 932 |

---

## 9. `tipos_acidente.csv` — 966.980 tipos, 7 colunas

| Variável | Descrição | Tipo | Domínio |
| --- | --- | --- | --- |
| `ano`, `id` | acidente | — | — |
| `ordem_tipo_acidente` | sequência do evento no acidente (1 = primeiro) | qualitativa ordinal | 1 a 15 |
| `tipo_acidente_original` | rótulo da PRF | qualitativa nominal | 21 rótulos; vazio em 41 |
| `tipo_acidente` | rótulo tratado (vazio vira "Não informado") | qualitativa nominal | 22 rótulos |
| `tipo_grupo` | grupo comparável entre 2017 e 2025 | qualitativa nominal | T00 a T16 |
| `tipo_acidente_status_ausencia` | `NA_OMISSAO` quando o tipo está vazio | — | 41 |

### Grupos de tipo (de `dados_revisados/equivalencias_tipos.csv`)

| Grupo | Rótulos | Tipos |
| --- | --- | ---: |
| T00 | sem tipo informado | 41 |
| T01 | Colisão traseira | 127.843 |
| T02 | Saída de leito carroçável | 137.254 |
| T03 | Colisão lateral; lateral mesmo sentido; lateral sentido oposto | 87.812 |
| T04 | Colisão transversal | 82.106 |
| T05 | Colisão frontal | 46.378 |
| T06 | Colisão com objeto; com objeto estático; com objeto em movimento | 94.500 |
| T07 | Capotamento | 63.220 |
| T08 | Tombamento | 130.780 |
| T09 | Queda de ocupante de veículo | 117.065 |
| T10 | Atropelamento de Pedestre | 31.319 |
| T11 | Atropelamento de Animal | 11.425 |
| T12 | Engavetamento | 10.831 |
| T13 | Derramamento de carga | 8.490 |
| T14 | Incêndio | 14.666 |
| T15 | Danos eventuais; Eventos atípicos | 3.227 |
| T16 | Sinistro pessoal de trânsito | 23 |

---

## 10. Tabelas de apoio

| Arquivo | Conteúdo |
| --- | --- |
| `validacao_por_ano.csv` | contagens do diagnóstico e estatísticas antes/depois (n, média, mediana, desvio padrão de idade e frota), por ano e no total |
| `manifesto_fontes.csv` | nome e SHA-256 de cada CSV original (versão analisada) |
| `equivalencias_tipos.csv` | rótulo de tipo → grupo T00–T16 |
| `Base_tratada/equivalencias_causas.csv` | rótulo de causa → grupo G01–G16 |

---

## 11. Armadilhas conhecidas

| Armadilha | O que fazer |
| --- | --- |
| Somar `mortos` depois de juntar tabelas | Contar óbitos em `pessoas.csv` (`mortos = 1`) ou deduplicar por `ano` + `pesid` |
| Ruptura de catálogo em 2021 (causas e tipos) | Comparar anos só por `causa_grupo` / `tipo_grupo` |
| Acidentes com várias causas ou tipos | `causa_principal = Sim`; menor `ordem_tipo_acidente` |
| Testemunhas nas análises de vítimas | Filtrar `incluir_analise_vitimas = 1` |
| Reboques nas análises de pessoas/condutores | Usar `pesid_status_ausencia` / `tipo_veiculo` para separar |
| Fabricante "NÃO INFORMADO" (64.621) | Filtrar antes de analisar fabricante |
| "Sol" e "Céu Claro" são categorias separadas | Manter separadas ou declarar a junção |
| "Camioneta" e "Caminhonete" são categorias diferentes | Manter separadas (distinção legítima) |
| UF da regional ≠ UF do acidente | Usar sempre `uf` para análise geográfica |
| `codigo_municipio_ibge` vazio | Cruzar com o IBGE por `uf` + `municipio_chave` |
| Idade e frota têm valores extremos legítimos | Reportar mediana junto da média |
