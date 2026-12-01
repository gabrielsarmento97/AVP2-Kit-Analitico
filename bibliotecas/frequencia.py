"""Contagens e distribuições de frequência simples e em classes (Aula 05).

Cada função recebe uma visão (DataFrame com uma linha por caso), valida se a
ferramenta serve para o tipo da variável e devolve um Resultado com a tabela,
o n válido, os ausentes e a justificativa técnica.
"""

import math

import numpy as np
import pandas as pd

from .comum import ErroKit, Resultado, fmt
from .variaveis import CONTINUA, DISCRETA, INDICADOR, NOMINAL, ORDINAL, eh_ano, variavel

# Discreta com mais valores diferentes que isto: a Aula 05 indica classes.
LIMITE_SIMPLES = 30
# Número de classes recomendado pela Aula 05.
K_MIN, K_MAX = 5, 20


def serie_valida(df: pd.DataFrame, nome: str):
    """Devolve (descrição da variável, valores válidos, nº de ausentes)."""

    v = variavel(nome)
    if nome not in df.columns:
        raise ErroKit(f'"{nome}" não está nesta visão. Ela pertence à tabela de {v.tabela}.')
    serie = df[nome]
    ausentes = int(serie.isna().sum())
    validos = serie.dropna()
    if validos.empty:
        raise ErroKit(f'"{nome}" não tem nenhum valor preenchido neste recorte.')
    return v, validos, ausentes


def tabela_frequencia(contagem: pd.Series, rotulo: str) -> pd.DataFrame:
    """Monta fi, fi%, Fi e Fi% a partir das contagens já na ordem desejada."""

    n = contagem.sum()
    tabela = pd.DataFrame({
        rotulo: contagem.index.astype(str),
        "fi": contagem.values,
        "fi%": contagem.values / n * 100,
        "Fi": contagem.cumsum().values,
        "Fi%": contagem.cumsum().values / n * 100,
    })
    return tabela


# ----------------------------------------------------------------------
# Contagens
# ----------------------------------------------------------------------
def contar_total(df: pd.DataFrame, unidade: str) -> Resultado:
    """Total de casos no recorte (cada linha da visão é um caso)."""

    return Resultado(
        titulo=f"Total de {unidade} no recorte", ferramenta="contagem",
        unidade=unidade, n_validos=len(df), medidas={f"Total de {unidade}": len(df)},
        justificativa=[f"Contagem de {unidade} distintos: a visão tem uma linha por caso, "
                       "então o total é o número de linhas (unidade de análise declarada)."],
    )


def contar_indicador(df: pd.DataFrame, nome: str, unidade: str) -> Resultado:
    """Quantos casos têm o indicador 0/1 igual a 1 (ex.: mortos, tem_curva)."""

    v, validos, ausentes = serie_valida(df, nome)
    if v.tipo != INDICADOR:
        raise ErroKit(f'"{nome}" não é um indicador 0/1. Use a distribuição de frequência.')
    casos = int(validos.sum())
    return Resultado(
        titulo=f"{v.rotulo}: casos no recorte", ferramenta="contagem", variaveis=(nome,),
        unidade=unidade, n_validos=len(validos), ausentes=ausentes,
        medidas={f"Casos ({v.rotulo})": casos, f"Total de {unidade}": len(validos),
                 "Proporção (%)": casos / len(validos) * 100},
        justificativa=[f'"{nome}" é um indicador 0/1: a soma é a contagem de casos; '
                       f"a proporção usa como base o total de {unidade} com valor válido (base de comparação)."],
    )


# ----------------------------------------------------------------------
# Distribuição simples
# ----------------------------------------------------------------------
def distribuicao_simples(df: pd.DataFrame, nome: str, unidade: str) -> Resultado:
    """Tabela de frequência com uma linha por valor/categoria (Aula 05)."""

    v, validos, ausentes = serie_valida(df, nome)
    if v.tipo == CONTINUA:
        raise ErroKit(f'"{nome}" é quantitativa contínua: os valores quase não se repetem, '
                      "e a tabela simples teria uma linha por valor.\n"
                      "  Use a distribuição em classes.")

    contagem = validos.value_counts(sort=False)
    if v.tipo == ORDINAL and v.ordem:
        contagem = contagem.reindex(list(v.ordem), fill_value=0)   # ordem natural
        ordem_txt = "na ordem natural das categorias (ordinal)"
    elif v.tipo == NOMINAL:
        contagem = contagem[contagem > 0].sort_values(ascending=False)
        ordem_txt = "da maior para a menor frequência (nominal: não há ordem natural)"
    else:
        contagem = contagem[contagem > 0].sort_index()
        ordem_txt = "em ordem crescente de valor"

    avisos = []
    if v.tipo == DISCRETA and len(contagem) > LIMITE_SIMPLES:
        avisos.append(f"{len(contagem)} valores diferentes: para discreta com muitos valores, "
                      "o indicado é a distribuição em classes.")
    if v.tipo == NOMINAL and len(contagem) > 40:
        avisos.append(f"{len(contagem)} categorias: considere filtrar o recorte "
                      "ou usar uma variável agrupada (ex.: causa_grupo).")

    return Resultado(
        titulo=f"Distribuição de frequência — {v.rotulo}", ferramenta="simples",
        variaveis=(nome,), unidade=unidade, n_validos=len(validos), ausentes=ausentes,
        tabela=tabela_frequencia(contagem, v.rotulo),
        justificativa=[
            f"Distribuição de frequência simples: \"{nome}\" é {v.tipo_texto}, "
            "com valores que se repetem; cada categoria é uma linha.",
            f"Linhas {ordem_txt}. fi% e Fi% sobre {fmt(len(validos), 0)} {unidade} com valor válido "
            f"({fmt(ausentes, 0)} ausentes ficam fora da base de cálculo).",
        ],
        avisos=avisos,
    )


# ----------------------------------------------------------------------
# Distribuição em classes
# ----------------------------------------------------------------------
def montar_classes(validos: pd.Series, discreta: bool, k=None, milhar=True):
    """Define as classes pela Aula 05. Devolve (limites, índice da classe de cada valor, textos).

    - k formal = √n (n ≥ 25), limitado a 5–20 classes (recomendação da Aula 05);
      n < 25 usa o procedimento informal (5 classes).
    - h = (maior − menor) ÷ k, nunca arredondado para baixo.
    - classes a |– b (inclui a, exclui b); a última é a |–| b (inclui o maior valor).
    """

    n = len(validos)
    menor, maior = float(validos.min()), float(validos.max())
    if maior == menor:
        raise ErroKit("Todos os valores são iguais: não há como formar classes.")

    textos = []
    if k is None:
        if n >= 25:
            k_formal = round(math.sqrt(n))
            k = min(max(k_formal, K_MIN), K_MAX)
            textos.append(f"Procedimento formal (n = {fmt(n, 0)} ≥ 25): k = √n = {fmt(k_formal, 0)}"
                          + (f", limitado a {k} (recomendação: de 5 a 20 classes)."
                             if k != k_formal else "."))
        else:
            k = K_MIN
            textos.append(f"Procedimento informal (n = {n} < 25): {k} classes definidas pelo Kit.")
    else:
        if not 1 <= int(k) <= 50:
            raise ErroKit("Número de classes deve ficar entre 1 e 50.")
        k = int(k)
        textos.append(f"Número de classes definido pelo analista: k = {k} (procedimento informal).")

    casas = 0 if discreta else 2
    h = (maior - menor) / k
    # h nunca arredonda para baixo: inteiro para discreta, 2 casas para contínua.
    h = math.ceil(h) if discreta else math.ceil(h * 100) / 100
    k_pedido = k
    k = max(1, math.ceil(round((maior - menor) / h, 9)))   # garante que o maior valor entra
    limites = [menor + i * h for i in range(k + 1)]
    textos.append(f"Amplitude de classe h = (maior − menor) ÷ k = "
                  f"({fmt(maior, casas, milhar)} − {fmt(menor, casas, milhar)}) "
                  f"÷ {k_pedido}, arredondada para cima: h = {fmt(h, casas)}"
                  + (f"; com esse h, bastam {k} classes para cobrir do menor ao maior valor."
                     if k != k_pedido else f"; {k} classes."))

    indice = np.floor((validos.to_numpy(dtype=float) - menor) / h).astype(int).clip(0, k - 1)
    return limites, indice, textos


def rotulos_classes(limites: list, milhar=True) -> list:
    """milhar=False quando os limites são anos (1950 |– 1954, não 1.950 |– 1.954)."""

    casas = 0 if all(float(x).is_integer() for x in limites) else 2
    rot = [f"{fmt(a, casas, milhar)} |– {fmt(b, casas, milhar)}" for a, b in zip(limites[:-1], limites[1:])]
    rot[-1] = rot[-1].replace("|–", "|–|")
    return rot


def distribuicao_classes(df: pd.DataFrame, nome: str, unidade: str, k=None) -> Resultado:
    """Tabela de frequência em classes (Aula 05), com ponto médio."""

    v, validos, ausentes = serie_valida(df, nome)
    if not v.quantitativa:
        raise ErroKit(f'"{nome}" é {v.tipo_texto}: classes só se aplicam a variáveis quantitativas.'
                      "\n  Use a distribuição de frequência simples.")

    milhar = not eh_ano(nome)
    limites, indice, textos = montar_classes(validos, v.tipo == DISCRETA, k, milhar)
    contagem = pd.Series(np.bincount(indice, minlength=len(limites) - 1),
                         index=rotulos_classes(limites, milhar))
    tabela = tabela_frequencia(contagem, f"{v.rotulo}" + (f" ({v.unidade})" if v.unidade else ""))
    tabela.insert(1, "PM", [(a + b) / 2 for a, b in zip(limites[:-1], limites[1:])])

    return Resultado(
        titulo=f"Distribuição de frequência em classes — {v.rotulo}", ferramenta="classes",
        variaveis=(nome,), unidade=unidade, n_validos=len(validos), ausentes=ausentes,
        tabela=tabela, dados=validos,
        extra={"limites": limites}, sem_milhar=() if milhar else ("PM",),
        justificativa=[
            f"Distribuição em classes: \"{nome}\" é quantitativa "
            f"{'discreta com muitos valores' if v.tipo == DISCRETA else 'contínua'}, "
            "então os valores são agrupados em intervalos (perde-se o valor exato).",
            *textos,
            "Notação a |– b inclui a e exclui b; a última classe |–| inclui o maior valor. "
            "PM = ponto médio da classe.",
            f"Base de cálculo: {fmt(len(validos), 0)} {unidade} com valor válido; {fmt(ausentes, 0)} ausentes.",
        ],
    )
