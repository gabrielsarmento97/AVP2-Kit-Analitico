"""Tabulação cruzada de duas variáveis (Aula 06).

O tipo de cruzamento é escolhido pelos tipos das variáveis:

- qualitativa × qualitativa: contagens + frequência relativa com base declarada
  (total geral, da linha ou da coluna);
- qualitativa × quantitativa: a quantitativa é agrupada em classes (Aula 05)
  e cruzada com as categorias; inclui resumo da quantitativa por categoria;
- quantitativa × quantitativa: não há tabela de frequência; analisa-se pelos
  pares (x, y) no gráfico de dispersão.

Variáveis de tempo (ano, data) e indicadores 0/1 entram como categorias.
"""

import pandas as pd

from .comum import ErroKit, Resultado, fmt
from .frequencia import montar_classes, rotulos_classes, serie_valida
from .variaveis import DISCRETA, NOMINAL, ORDINAL, eh_ano, variavel

BASES = {"total": "total geral", "linha": "total da linha", "coluna": "total da coluna"}
# Acima disto a tabela fica ilegível no terminal; pede-se para filtrar.
MAX_CATEGORIAS = 60
# No cruzamento quali × quanti, cada categoria vira uma linha/box-plot.
MAX_CATEGORIAS_QN = 30


def _eh_categoria(v) -> bool:
    return not v.quantitativa


def _ordenar(serie_categorias: pd.Index, v, totais: pd.Series) -> list:
    """Ordem das categorias: ordinal na ordem natural; nominal pela frequência."""

    if v.tipo == ORDINAL and v.ordem:
        return [c for c in v.ordem if c in serie_categorias]
    if v.tipo == NOMINAL:
        return list(totais.sort_values(ascending=False).index)
    return sorted(serie_categorias)


def _pares_validos(df, linha, coluna):
    if linha == coluna:
        raise ErroKit("Escolha duas variáveis diferentes para cruzar.")
    vl, _, _ = serie_valida(df, linha)
    vc, _, _ = serie_valida(df, coluna)
    pares = df[[linha, coluna]].dropna()
    if pares.empty:
        raise ErroKit("Nenhum caso tem as duas variáveis preenchidas neste recorte.")
    return vl, vc, pares, len(df) - len(pares)


def tabulacao_cruzada(df: pd.DataFrame, linha: str, coluna: str, unidade: str,
                      base: str = "linha") -> Resultado:
    """Escolhe o cruzamento adequado aos tipos das duas variáveis."""

    vl, vc = variavel(linha), variavel(coluna)
    if _eh_categoria(vl) and _eh_categoria(vc):
        return _quali_quali(df, linha, coluna, unidade, base)
    if _eh_categoria(vl) != _eh_categoria(vc):
        # Sempre categoria nas linhas e quantitativa em classes nas colunas.
        cat, num = (linha, coluna) if _eh_categoria(vl) else (coluna, linha)
        return _quali_quanti(df, cat, num, unidade)
    return _quanti_quanti(df, linha, coluna, unidade)


def _quali_quali(df, linha, coluna, unidade, base) -> Resultado:
    if base not in BASES:
        raise ErroKit(f"Base da frequência relativa deve ser: {', '.join(BASES)}.")
    vl, vc, pares, perdidos = _pares_validos(df, linha, coluna)
    a = pares[linha].astype(object)
    b = pares[coluna].astype(object)
    contagem = pd.crosstab(a, b)
    if max(contagem.shape) > MAX_CATEGORIAS:
        raise ErroKit(f"Cruzamento com {contagem.shape[0]} × {contagem.shape[1]} categorias: "
                      f"ilegível (limite {MAX_CATEGORIAS}). Filtre o recorte ou use uma variável agrupada.")
    contagem = contagem.loc[_ordenar(contagem.index, vl, contagem.sum(axis=1)),
                            _ordenar(contagem.columns, vc, contagem.sum(axis=0))]

    if base == "total":
        percentual = contagem / contagem.values.sum() * 100
    elif base == "linha":
        percentual = contagem.div(contagem.sum(axis=1), axis=0) * 100
    else:
        percentual = contagem.div(contagem.sum(axis=0), axis=1) * 100

    com_totais = contagem.copy()
    com_totais["Total"] = com_totais.sum(axis=1)
    com_totais.loc["Total"] = com_totais.sum(axis=0)
    com_totais.index.name, com_totais.columns.name = vl.rotulo, vc.rotulo
    percentual.index.name, percentual.columns.name = vl.rotulo, vc.rotulo

    return Resultado(
        titulo=f"Tabulação cruzada — {vl.rotulo} × {vc.rotulo}", ferramenta="cruzada_qq",
        variaveis=(linha, coluna), unidade=unidade, n_validos=len(pares), ausentes=perdidos,
        tabela=com_totais.reset_index(),
        extra={"percentual": percentual.reset_index(), "base": base, "contagem": contagem},
        sem_milhar=(vl.rotulo,) if eh_ano(linha) else (),
        justificativa=[
            f"Tabulação cruzada qualitativa × qualitativa: \"{linha}\" ({vl.tipo_texto}) "
            f"nas linhas e \"{coluna}\" ({vc.tipo_texto}) nas colunas; células = contagens de {unidade}.",
            f"Frequência relativa sobre o {BASES[base]}"
            + {"total": ": % de todos os casos em cada combinação.",
               "linha": ": compara a distribuição da coluna entre as categorias da linha.",
               "coluna": ": compara a distribuição da linha entre as categorias da coluna."}[base],
            "Comparar grupos sempre pelos percentuais, nunca pelos valores absolutos (grupos de "
            "tamanhos diferentes enganam). Inversão de padrão entre grupos indica associação.",
            f"Base: {fmt(len(pares), 0)} {unidade} com as duas variáveis preenchidas; "
            f"{fmt(perdidos, 0)} ficaram fora por ausência em alguma delas.",
        ],
    )


def _quali_quanti(df, cat, num, unidade) -> Resultado:
    vcat, vnum, pares, perdidos = _pares_validos(df, cat, num)
    categorias = pares[cat].astype(object)
    if categorias.nunique() > MAX_CATEGORIAS_QN:
        raise ErroKit(f'"{cat}" tem {categorias.nunique()} categorias neste recorte (limite '
                      f"{MAX_CATEGORIAS_QN}). Filtre o recorte ou use uma variável agrupada.")

    milhar = not eh_ano(num)
    limites, indice, textos = montar_classes(pares[num], vnum.tipo == DISCRETA, milhar=milhar)
    rotulos = rotulos_classes(limites, milhar)
    classes = pd.Categorical([rotulos[i] for i in indice], categories=rotulos, ordered=True)
    contagem = pd.crosstab(categorias.to_numpy(), classes)
    contagem = contagem.loc[_ordenar(contagem.index, vcat, contagem.sum(axis=1))]
    contagem["Total"] = contagem.sum(axis=1)
    contagem.loc["Total"] = contagem.sum(axis=0)
    contagem.index.name = vcat.rotulo
    contagem.columns.name = f"{vnum.rotulo}" + (f" ({vnum.unidade})" if vnum.unidade else "")

    # Resumo da quantitativa em cada categoria (base dos box-plots lado a lado).
    grupos = pares.assign(_cat=categorias).groupby("_cat", observed=True)[num]
    por_categoria = pd.DataFrame({
        "n": grupos.size(), "Média": grupos.mean(), "Mediana": grupos.median(),
        "Desvio padrão": grupos.std(ddof=0),
    })
    por_categoria["CV (%)"] = por_categoria["Desvio padrão"] / por_categoria["Média"] * 100
    por_categoria = por_categoria.loc[[c for c in contagem.index if c != "Total"]]
    por_categoria.index.name = vcat.rotulo

    return Resultado(
        titulo=f"Tabulação cruzada — {vcat.rotulo} × {vnum.rotulo} (em classes)",
        ferramenta="cruzada_qn", variaveis=(cat, num), unidade=unidade,
        n_validos=len(pares), ausentes=perdidos, tabela=contagem.reset_index(),
        dados=pares.assign(**{cat: categorias}),
        extra={"por_categoria": por_categoria.reset_index()},
        # Anos sem ponto de milhar: a categoria (se for o ano) e a média/mediana
        # do resumo por categoria (se a quantitativa for um ano).
        sem_milhar=((vcat.rotulo,) if eh_ano(cat) else ()) + (() if milhar else ("Média", "Mediana")),
        justificativa=[
            f"Tabulação cruzada qualitativa × quantitativa: \"{num}\" ({vnum.tipo_texto}) "
            f"agrupada em classes e cruzada com as categorias de \"{cat}\" ({vcat.tipo_texto}).",
            *textos,
            "Tabela complementar: média, mediana e desvio padrão (populacional) de "
            f"\"{num}\" em cada categoria, para comparar os grupos.",
            f"Base: {fmt(len(pares), 0)} {unidade} com as duas variáveis preenchidas; "
            f"{fmt(perdidos, 0)} ficaram fora por ausência em alguma delas.",
        ],
    )


def _quanti_quanti(df, x, y, unidade) -> Resultado:
    vx, vy, pares, perdidos = _pares_validos(df, x, y)
    amostra = pares.head(15).reset_index(drop=True)
    amostra.columns = [vx.rotulo, vy.rotulo]
    return Resultado(
        titulo=f"Cruzamento — {vx.rotulo} × {vy.rotulo}", ferramenta="cruzada_nn",
        variaveis=(x, y), unidade=unidade, n_validos=len(pares), ausentes=perdidos,
        tabela=amostra, dados=pares,
        sem_milhar=tuple(v.rotulo for n, v in ((x, vx), (y, vy)) if eh_ano(n)),
        justificativa=[
            f"Cruzamento quantitativa × quantitativa: \"{x}\" e \"{y}\" são quantitativas, "
            "então não se monta distribuição de frequência; cada caso é um par ordenado (x, y).",
            "A análise é feita pelo gráfico de dispersão: os pontos sobem juntos, descem juntos "
            "ou não têm padrão? A tabela mostra só os primeiros pares, como exemplo.",
            f"Base: {fmt(len(pares), 0)} pares completos; {fmt(perdidos, 0)} {unidade} ficaram fora "
            "por ausência em alguma das variáveis.",
        ],
        avisos=["Gere o gráfico de dispersão para analisar a relação."],
    )
