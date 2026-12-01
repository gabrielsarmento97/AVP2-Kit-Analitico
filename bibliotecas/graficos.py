"""Geração dos gráficos em PNG (Aula 06).

opcoes(resultado) devolve só os gráficos compatíveis com a análise e com o
tipo das variáveis, o recomendado primeiro. Gráfico inadequado (ex.:
histograma de variável qualitativa) nem aparece. O de setores (pizza) ficou
de fora de propósito: a Aula 06 não o recomenda.

Todo gráfico sai com título, recorte, eixos com rótulo e unidade, e rodapé
com unidade, n e fonte. Os arquivos vão para Kit_Analítico/graficos/.
"""

from datetime import datetime
from pathlib import Path

import matplotlib

matplotlib.use("Agg")   # só gera arquivos; não abre janela
import matplotlib.pyplot as plt                     # noqa: E402
import numpy as np                                  # noqa: E402
from matplotlib.ticker import FuncFormatter         # noqa: E402

from .comum import ErroKit, Resultado, fmt          # noqa: E402
from .frequencia import montar_classes   # noqa: E402
from .variaveis import (DISCRETA, INDICADOR, NOMINAL, ORDINAL, TEMPO,  # noqa: E402
                        eh_ano, variavel)

PASTA = Path(__file__).resolve().parents[1] / "graficos"
FONTE = "Fonte: PRF 2017–2025, base tratada"
COR = "#2f6db5"
# Cores das categorias nos cruzamentos: as 10 cores padrão do matplotlib
# (escuras da tab20 = tab10) e depois as 10 versões claras. Até 10 categorias
# fica igual ao padrão; de 11 a 20 não repete cor.
_TAB20 = plt.colormaps["tab20"].colors
CORES = list(_TAB20[0::2]) + list(_TAB20[1::2])
EIXO_BR = FuncFormatter(lambda x, _: fmt(x, 0) if float(x).is_integer() else fmt(x, 1))
# Eixo de anos: sem ponto de milhar (2017, não 2.017).
EIXO_ANO = FuncFormatter(lambda x, _: fmt(x, 0, False) if float(x).is_integer() else fmt(x, 1, False))


def _eixo(nome: str) -> FuncFormatter:
    """Formatador do eixo que mostra os valores da variável."""

    return EIXO_ANO if eh_ano(nome) else EIXO_BR


# ----------------------------------------------------------------------
# Apoio
# ----------------------------------------------------------------------
def _figura(res: Resultado, recorte: str, largura=10, altura=6, titulo=None):
    fig, ax = plt.subplots(figsize=(largura, altura))
    titulo = (titulo or res.titulo) + (f"\n{recorte}" if recorte else "")
    ax.set_title(titulo, fontsize=12)
    fig.text(0.01, 0.01, f"Unidade: {res.unidade} | n = {fmt(res.n_validos, 0)} | {FONTE}",
             fontsize=8, color="#555555")
    return fig, ax


def _salvar(fig, res: Resultado, tipo: str) -> Path:
    PASTA.mkdir(exist_ok=True)
    nome = f"{datetime.now():%Y%m%d_%H%M%S}_{tipo}_{'_x_'.join(res.variaveis) or res.ferramenta}.png"
    caminho = PASTA / nome
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(caminho, dpi=150)
    plt.close(fig)
    return caminho


def _rotulo_eixo(nome: str) -> str:
    v = variavel(nome)
    return v.rotulo + (f" ({v.unidade})" if v.unidade else "")


def _categorias_e_contagens(res: Resultado):
    """Categorias e fi a partir da tabela de frequência (ou dos dados brutos)."""

    if res.tabela is not None and "fi" in res.tabela.columns:
        return list(res.tabela.iloc[:, 0].astype(str)), list(res.tabela["fi"])
    contagem = res.dados.value_counts()
    v = variavel(res.variaveis[0])
    if v.tipo == ORDINAL and v.ordem:
        contagem = contagem.reindex(list(v.ordem), fill_value=0)
    else:
        contagem = contagem[contagem > 0].sort_values(ascending=False)
    return list(contagem.index.astype(str)), list(contagem.values)


def _classes(res: Resultado):
    """Limites e fi das classes: da tabela (se já for em classes) ou calculadas."""

    if res.ferramenta == "classes":
        return res.extra["limites"], list(res.tabela["fi"])
    v = variavel(res.variaveis[0])
    limites, indice, _ = montar_classes(res.dados, v.tipo == DISCRETA)
    return limites, list(np.bincount(indice, minlength=len(limites) - 1))


# ----------------------------------------------------------------------
# Gráficos de uma variável
# ----------------------------------------------------------------------
def colunas(res, recorte, horizontal=False):
    cats, fi = _categorias_e_contagens(res)
    fig, ax = _figura(res, recorte, altura=max(6, len(cats) * 0.3) if horizontal else 6)
    if horizontal:
        ax.barh(cats[::-1], fi[::-1], color=COR)
        ax.xaxis.set_major_formatter(EIXO_BR)
        ax.set_xlabel(f"Frequência absoluta ({res.unidade})")
        ax.set_ylabel(_rotulo_eixo(res.variaveis[0]))
    else:
        ax.bar(cats, fi, color=COR)
        ax.yaxis.set_major_formatter(EIXO_BR)
        ax.set_ylabel(f"Frequência absoluta ({res.unidade})")
        ax.set_xlabel(_rotulo_eixo(res.variaveis[0]))
        if len(cats) > 6:
            plt.setp(ax.get_xticklabels(), rotation=45, ha="right")
    tipo = "barras" if horizontal else "colunas"
    return _salvar(fig, res, tipo), (
        f"Gráfico de {tipo}: compara quantidades entre categorias"
        + (" com os valores na horizontal, útil para rótulos longos." if horizontal else "."))


def barras(res, recorte):
    return colunas(res, recorte, horizontal=True)


def pareto(res, recorte):
    cats, fi = _categorias_e_contagens(res)
    ordem = np.argsort(fi)[::-1]
    cats, fi = [cats[i] for i in ordem], np.array(fi)[ordem]
    acumulado = fi.cumsum() / fi.sum() * 100
    fig, ax = _figura(res, recorte)
    ax.bar(cats, fi, color=COR)
    ax.yaxis.set_major_formatter(EIXO_BR)
    ax.set_ylabel(f"Frequência absoluta ({res.unidade})")
    ax.set_xlabel(_rotulo_eixo(res.variaveis[0]))
    plt.setp(ax.get_xticklabels(), rotation=45, ha="right")
    ax2 = ax.twinx()
    ax2.plot(cats, acumulado, color="#c0392b", marker="o")
    ax2.set_ylim(0, 105)
    ax2.set_ylabel("% acumulado")
    ax2.axhline(80, color="#999999", linestyle="--", linewidth=0.8)
    return _salvar(fig, res, "pareto"), (
        "Diagrama de Pareto: categorias da maior para a menor frequência com o % "
        "acumulado, para priorizar as poucas categorias que concentram a maior parte dos casos.")


def linhas(res, recorte):
    cats, fi = _categorias_e_contagens(res)
    pares = sorted(zip(cats, fi))
    cats, fi = [c for c, _ in pares], [f for _, f in pares]
    fig, ax = _figura(res, recorte)
    ax.plot(cats, fi, marker="o", color=COR)
    for x, y in zip(cats, fi):
        ax.annotate(fmt(y, 0), (x, y), textcoords="offset points", xytext=(0, 6),
                    ha="center", fontsize=8)
    ax.yaxis.set_major_formatter(EIXO_BR)
    ax.set_ylabel(f"Frequência absoluta ({res.unidade})")
    ax.set_xlabel(_rotulo_eixo(res.variaveis[0]))
    return _salvar(fig, res, "linhas"), (
        "Gráfico de linhas / série temporal: o eixo x é o tempo (só ordena) e o "
        "eixo y a variável; enfatiza a evolução ao longo do período.")


def histograma(res, recorte):
    limites, fi = _classes(res)
    fig, ax = _figura(res, recorte)
    larguras = np.diff(limites)
    ax.bar(limites[:-1], fi, width=larguras, align="edge", color=COR, edgecolor="white")
    ax.yaxis.set_major_formatter(EIXO_BR)
    ax.xaxis.set_major_formatter(_eixo(res.variaveis[0]))
    ax.set_xticks(limites)
    plt.setp(ax.get_xticklabels(), rotation=45, ha="right")
    ax.set_ylabel(f"Frequência absoluta ({res.unidade})")
    ax.set_xlabel(_rotulo_eixo(res.variaveis[0]))
    return _salvar(fig, res, "histograma"), (
        "Histograma: distribuição de frequência em classes de uma variável "
        "quantitativa; as colunas se tocam porque o eixo é contínuo.")


def ogiva(res, recorte):
    limites, fi = _classes(res)
    acumulada = np.concatenate([[0], np.cumsum(fi)])
    fig, ax = _figura(res, recorte)
    ax.plot(limites, acumulada, marker="o", color=COR)
    ax.yaxis.set_major_formatter(EIXO_BR)
    ax.xaxis.set_major_formatter(_eixo(res.variaveis[0]))
    ax.set_ylabel(f"Frequência acumulada Fi ({res.unidade})")
    ax.set_xlabel(_rotulo_eixo(res.variaveis[0]) + " — fronteira superior da classe")
    return _salvar(fig, res, "ogiva"), (
        "Ogiva: frequência acumulada na fronteira superior de cada classe; começa "
        "em 0, termina em n e nunca desce. A subida mais íngreme é a classe mais frequente.")


def boxplot(res, recorte):
    fig, ax = _figura(res, recorte, altura=5)
    ax.boxplot(res.dados.to_numpy(dtype=float), vert=False, widths=0.5,
               flierprops={"markersize": 2, "alpha": 0.3})
    ax.set_yticks([])
    ax.xaxis.set_major_formatter(_eixo(res.variaveis[0]))
    ax.set_xlabel(_rotulo_eixo(res.variaveis[0]))
    return _salvar(fig, res, "boxplot"), (
        "Box-plot: mínimo, Q1, mediana, Q3, máximo e valores discrepantes (pontos); "
        "a caixa vai de Q1 a Q3 e mostra os 50% centrais.")


# ----------------------------------------------------------------------
# Gráficos de cruzamento
# ----------------------------------------------------------------------
def colunas_agrupadas(res, recorte, empilhadas=False):
    pct = res.extra["percentual"].set_index(res.extra["percentual"].columns[0])
    base = {"total": "do total geral", "linha": "da linha", "coluna": "da coluna"}[res.extra["base"]]
    fig, ax = _figura(res, recorte, largura=11)
    # As colunas podem ser números (ano, indicador 0/1): busca pelo nome original
    # e converte para texto só no rótulo da legenda.
    linhas_, cols = list(pct.index.astype(str)), list(pct.columns)
    x = np.arange(len(linhas_))
    if empilhadas:
        fundo = np.zeros(len(linhas_))
        for i, c in enumerate(cols):
            ax.bar(x, pct[c].to_numpy(), bottom=fundo, label=str(c), color=CORES[i % len(CORES)])
            fundo += pct[c].to_numpy()
    else:
        largura = 0.8 / len(cols)
        for i, c in enumerate(cols):
            ax.bar(x + i * largura - 0.4 + largura / 2, pct[c].to_numpy(), width=largura,
                   label=str(c), color=CORES[i % len(CORES)])
    ax.set_xticks(x, linhas_)
    if len(linhas_) > 6:
        plt.setp(ax.get_xticklabels(), rotation=45, ha="right")
    ax.set_ylabel(f"% {base}")
    ax.set_xlabel(_rotulo_eixo(res.variaveis[0]))
    # Legenda fora da área das barras (à direita), para não cobrir os dados
    # quando há muitas categorias ou rótulos longos.
    ax.legend(title=variavel(res.variaveis[1]).rotulo, fontsize=8,
              loc="upper left", bbox_to_anchor=(1.01, 1), borderaxespad=0)
    tipo = "colunas_empilhadas" if empilhadas else "colunas_agrupadas"
    return _salvar(fig, res, tipo), (
        f"Colunas {'empilhadas' if empilhadas else 'agrupadas'} em % {base}: compara "
        "as categorias pelos percentuais, não pelos absolutos, porque os grupos têm tamanhos diferentes.")


def colunas_empilhadas(res, recorte):
    return colunas_agrupadas(res, recorte, empilhadas=True)


def boxplot_grupos(res, recorte):
    cat, num = res.variaveis
    tabela = res.extra["por_categoria"]
    categorias = list(tabela.iloc[:, 0])
    grupos = [res.dados.loc[res.dados[cat] == c, num].to_numpy(dtype=float) for c in categorias]
    fig, ax = _figura(res, recorte, largura=11,
                      titulo=f"{variavel(num).rotulo} por {variavel(cat).rotulo.lower()}")
    ax.boxplot(grupos, widths=0.5, flierprops={"markersize": 2, "alpha": 0.3})
    ax.set_xticks(range(1, len(categorias) + 1), [str(c) for c in categorias])
    if len(categorias) > 6:
        plt.setp(ax.get_xticklabels(), rotation=45, ha="right")
    ax.yaxis.set_major_formatter(_eixo(num))
    ax.set_ylabel(_rotulo_eixo(num))
    ax.set_xlabel(_rotulo_eixo(cat))
    return _salvar(fig, res, "boxplot_grupos"), (
        "Box-plots lado a lado: comparam a mesma variável quantitativa entre grupos; "
        "mediana mais alta = valores maiores, caixa maior = mais dispersão, pontos = discrepantes.")


def dispersao(res, recorte):
    x, y = res.variaveis
    fig, ax = _figura(res, recorte)
    ax.scatter(res.dados[x], res.dados[y], s=3, alpha=0.2, color=COR, rasterized=True)
    ax.xaxis.set_major_formatter(_eixo(x))
    ax.yaxis.set_major_formatter(_eixo(y))
    ax.set_xlabel(_rotulo_eixo(x))
    ax.set_ylabel(_rotulo_eixo(y))
    return _salvar(fig, res, "dispersao"), (
        "Gráfico de dispersão: cada ponto é um caso (x, y); mostra se as duas "
        "variáveis quantitativas sobem juntas, descem juntas ou não têm padrão.")


# ----------------------------------------------------------------------
# Escolha dos gráficos compatíveis
# ----------------------------------------------------------------------
def opcoes(res: Resultado) -> list:
    """Lista de (nome, função) compatíveis com o resultado; o primeiro é o recomendado."""

    f = res.ferramenta
    if f == "classes":
        return [("Histograma", histograma), ("Ogiva (frequência acumulada)", ogiva), ("Box-plot", boxplot)]
    if f == "cruzada_qq":
        return [("Colunas agrupadas (%)", colunas_agrupadas), ("Colunas empilhadas (%)", colunas_empilhadas)]
    if f == "cruzada_qn":
        return [("Box-plots lado a lado", boxplot_grupos)]
    if f == "cruzada_nn":
        return [("Dispersão", dispersao)]
    if f in ("simples", "central", "dispersao", "resumo") and res.variaveis:
        v = variavel(res.variaveis[0])
        if v.quantitativa and f != "simples":
            return [("Histograma", histograma), ("Box-plot", boxplot), ("Ogiva (frequência acumulada)", ogiva)]
        if v.tipo == TEMPO:
            return [("Linhas (série temporal)", linhas), ("Colunas", colunas)]
        if v.tipo == NOMINAL:
            muitas = (len(res.tabela) if res.tabela is not None else res.dados.nunique()) > 12
            lista = [("Colunas", colunas), ("Barras horizontais", barras), ("Pareto (para priorizar)", pareto)]
            return [lista[1], lista[0], lista[2]] if muitas else lista
        if v.tipo in (ORDINAL, INDICADOR, DISCRETA):
            return [("Colunas", colunas), ("Barras horizontais", barras)]
    return []


def gerar(res: Resultado, indice: int, recorte: str = ""):
    """Gera o gráfico de posição `indice` em opcoes(res). Devolve (caminho, justificativa)."""

    lista = opcoes(res)
    if not lista:
        raise ErroKit("Não há gráfico adequado para este resultado.")
    if not 0 <= indice < len(lista):
        raise ErroKit("Opção de gráfico inválida.")
    return lista[indice][1](res, recorte)
