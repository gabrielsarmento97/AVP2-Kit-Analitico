"""Medidas de tendência central (Aula 07) e de dispersão (Aula 08).

Validação: média, mediana e todas as medidas de dispersão exigem variável
quantitativa. Para qualitativas (e tempo), a única medida é a moda (Aula 07).
A base é um censo do recorte, então variância e desvio padrão usam a fórmula
populacional (÷ N, Aula 08).
"""

import numpy as np
import pandas as pd

from .comum import ErroKit, Resultado, fmt, fmt_valor
from .frequencia import serie_valida
from .variaveis import TEMPO, eh_ano

# Tolerância do Kit para chamar a distribuição de "aproximadamente simétrica":
# |média − mediana| até 5% do desvio padrão. Critério prático, não da aula.
TOLERANCIA_SIMETRIA = 0.05


def _moda(validos: pd.Series):
    """Devolve (lista de modas, frequência da moda, texto de classificação)."""

    contagem = validos.value_counts()
    contagem = contagem[contagem > 0]
    maior = int(contagem.max())
    modas = list(contagem[contagem == maior].index)
    if maior == 1 and len(validos) > 1:
        return [], 1, "amodal (nenhum valor se repete)"
    if len(modas) == 1:
        return modas, maior, "unimodal"
    return modas, maior, ("bimodal" if len(modas) == 2 else f"multimodal ({len(modas)} modas)")


def _texto_moda(modas: list, milhar=True) -> str:
    if not modas:
        return "não há (amodal)"
    mostrar = [fmt_valor(m.item() if isinstance(m, np.generic) else m, milhar) for m in modas[:5]]
    return "; ".join(mostrar) + (" …" if len(modas) > 5 else "")


def quartis(validos: pd.Series):
    """Q1, Q2 e Q3 pelo método da Aula 06: Q1 = mediana da metade de baixo,
    Q3 = mediana da metade de cima (com n ímpar, a mediana fica fora das metades)."""

    x = np.sort(validos.to_numpy(dtype=float))
    n = len(x)
    baixo, cima = (x[: n // 2], x[n // 2 + 1:]) if n % 2 else (x[: n // 2], x[n // 2:])
    if len(baixo) == 0:
        return x[0], x[0], x[0]
    return float(np.median(baixo)), float(np.median(x)), float(np.median(cima))


def _exigir_quantitativa(v, nome: str, o_que: str):
    if not v.quantitativa:
        motivo = ("Média e dispersão de um período não respondem à pergunta: ele só ordena os casos."
                  if v.tipo == TEMPO else
                  "Média, mediana e medidas de dispersão exigem variável quantitativa.")
        raise ErroKit(f'{o_que} não se aplica: "{nome}" é {v.tipo_texto}.\n  {motivo}'
                      "\n  Para essa variável, use a moda ou a distribuição de frequência.")


def _forma(media: float, mediana: float, desvio: float) -> str:
    if desvio == 0 or abs(media - mediana) <= TOLERANCIA_SIMETRIA * desvio:
        return "aproximadamente simétrica (média ≈ mediana)"
    if media > mediana:
        return "assimétrica à direita (média > mediana: cauda e valores extremos à direita)"
    return "assimétrica à esquerda (média < mediana: cauda e valores extremos à esquerda)"


# ----------------------------------------------------------------------
# Tendência central
# ----------------------------------------------------------------------
def tendencia_central(df: pd.DataFrame, nome: str, unidade: str) -> Resultado:
    v, validos, ausentes = serie_valida(df, nome)
    modas, freq, classe = _moda(validos)
    base = dict(variaveis=(nome,), unidade=unidade, n_validos=len(validos), ausentes=ausentes,
                ferramenta="central", dados=validos,
                sem_milhar=("Média", "Mediana") if eh_ano(nome) else ())

    if not v.quantitativa:
        # Qualitativa ou tempo: só a moda faz sentido (Aula 07).
        # Tempo (ano, data) é numérico, mas a média de um período não tem leitura útil.
        if v.tipo == TEMPO:
            motivo = "Média e mediana de um período não respondem à pergunta: ele só ordena os casos."
            aviso = "Média e mediana não foram calculadas porque a variável marca o período."
        else:
            motivo = "Média e mediana exigem valores numéricos."
            aviso = "Média e mediana não foram calculadas porque a variável não é quantitativa."
        return Resultado(
            titulo=f"Tendência central — {v.rotulo}",
            medidas={"Moda": _texto_moda(modas, not eh_ano(nome)),
                     "Frequência da moda": freq,
                     "Frequência da moda (%)": freq / len(validos) * 100,
                     "Classificação": classe},
            justificativa=[
                f'"{nome}" é {v.tipo_texto}: a moda é a única medida de tendência central '
                f"aplicável. {motivo}",
                f"Base: {fmt(len(validos), 0)} {unidade} com valor válido; {fmt(ausentes, 0)} ausentes.",
            ],
            avisos=[aviso],
            **base,
        )

    media, mediana = float(validos.mean()), float(validos.median())
    desvio = float(validos.std(ddof=0))
    forma = _forma(media, mediana, desvio)
    avisos = []
    if "assimétrica" in forma:
        avisos.append("Distribuição assimétrica: a média é puxada pelos extremos; "
                      "reporte a mediana junto da média.")
    if v.tipo == "continua":
        avisos.append("Variável contínua: a moda dos valores brutos diz pouco; "
                      "prefira a classe modal na distribuição em classes.")
    return Resultado(
        titulo=f"Tendência central — {v.rotulo}" + (f" ({v.unidade})" if v.unidade else ""),
        medidas={"Média": media, "Mediana": mediana, "Moda": _texto_moda(modas, not eh_ano(nome)),
                 "Classificação da moda": classe, "Forma da distribuição": forma},
        justificativa=[
            f'"{nome}" é {v.tipo_texto}: média, mediana e moda se aplicam.',
            "Média aritmética com todos os valores válidos; mediana = valor central dos dados "
            "ordenados (não é afetada por extremos).",
            f"Forma da distribuição: {forma}. Critério do Kit: |média − mediana| até "
            f"{int(TOLERANCIA_SIMETRIA * 100)}% do desvio padrão = aproximadamente simétrica.",
            f"Base: {fmt(len(validos), 0)} {unidade} com valor válido; {fmt(ausentes, 0)} ausentes "
            "(calculado só com os válidos).",
        ],
        avisos=avisos,
        **base,
    )


# ----------------------------------------------------------------------
# Dispersão
# ----------------------------------------------------------------------
def dispersao(df: pd.DataFrame, nome: str, unidade: str) -> Resultado:
    v, validos, ausentes = serie_valida(df, nome)
    _exigir_quantitativa(v, nome, "Medida de dispersão")

    media = float(validos.mean())
    variancia = float(validos.var(ddof=0))
    desvio = variancia ** 0.5
    amplitude = float(validos.max() - validos.min())
    cv = desvio / media * 100 if media != 0 else None
    fora = int(((validos < media - 3 * desvio) | (validos > media + 3 * desvio)).sum())

    medidas = {
        "Mínimo": float(validos.min()), "Máximo": float(validos.max()),
        "Amplitude": amplitude, "Média": media,
        "Variância (populacional)": variancia, "Desvio padrão (populacional)": desvio,
        "Média ± desvio padrão": f"{fmt(media, milhar=not eh_ano(nome))} ± {fmt(desvio)}",
        "Coeficiente de variação (%)": cv if cv is not None else "não definido (média = 0)",
        "Valores fora de média ± 3σ": fora,
    }
    avisos = []
    if fora:
        avisos.append(f"{fmt(fora, 0)} valores fora de média ± 3σ. Esse critério é só um exemplo "
                      "entre outros: com assimetria forte, o próprio extremo infla o σ e pode se esconder.")
    if v.tipo == "continua" and nome in ("latitude", "longitude"):
        avisos.append("Coordenadas: dispersão em graus tem leitura limitada; prefira mapas ou recortes por UF.")
    return Resultado(
        titulo=f"Medidas de dispersão — {v.rotulo}" + (f" ({v.unidade})" if v.unidade else ""),
        ferramenta="dispersao", variaveis=(nome,), unidade=unidade,
        n_validos=len(validos), ausentes=ausentes, medidas=medidas, dados=validos,
        sem_milhar=("Mínimo", "Máximo", "Média") if eh_ano(nome) else (),
        justificativa=[
            f'"{nome}" é {v.tipo_texto}: medidas de dispersão se aplicam.',
            "Variância e desvio padrão populacionais (÷ N): a base é um censo do recorte, "
            "não uma amostra. O desvio volta à unidade original da variável.",
            "CV = desvio ÷ média × 100: dispersão relativa, adimensional, para comparar grupos "
            "com médias diferentes.",
            f"Base: {fmt(len(validos), 0)} {unidade} com valor válido; {fmt(ausentes, 0)} ausentes.",
        ],
        avisos=avisos,
    )


# ----------------------------------------------------------------------
# Resumo completo
# ----------------------------------------------------------------------
def resumo(df: pd.DataFrame, nome: str, unidade: str) -> Resultado:
    """Tudo de uma variável de uma vez; para qualitativas, o que se aplica."""

    v, validos, ausentes = serie_valida(df, nome)
    if not v.quantitativa:
        modas, freq, classe = _moda(validos)
        return Resultado(
            titulo=f"Resumo — {v.rotulo}", ferramenta="resumo", variaveis=(nome,),
            unidade=unidade, n_validos=len(validos), ausentes=ausentes, dados=validos,
            medidas={"Tipo": v.tipo_texto, "Casos válidos": len(validos), "Ausentes": ausentes,
                     "Categorias distintas": int(validos.nunique()),
                     "Moda": _texto_moda(modas, not eh_ano(nome)),
                     "Frequência da moda (%)": freq / len(validos) * 100},
            justificativa=[f'"{nome}" é {v.tipo_texto}: resumo por contagem e moda. '
                           "Medidas numéricas não se aplicam."],
        )

    q1, q2, q3 = quartis(validos)
    media = float(validos.mean())
    desvio = float(validos.std(ddof=0))
    modas, _, classe = _moda(validos)
    return Resultado(
        titulo=f"Resumo — {v.rotulo}" + (f" ({v.unidade})" if v.unidade else ""),
        ferramenta="resumo", variaveis=(nome,), unidade=unidade,
        n_validos=len(validos), ausentes=ausentes, dados=validos,
        sem_milhar=(("Mínimo", "Q1", "Mediana (Q2)", "Q3", "Máximo", "Média")
                    if eh_ano(nome) else ()),
        medidas={"Tipo": v.tipo_texto, "Casos válidos": len(validos), "Ausentes": ausentes,
                 "Mínimo": float(validos.min()), "Q1": q1, "Mediana (Q2)": q2, "Q3": q3,
                 "Máximo": float(validos.max()), "Amplitude interquartil (Q3 − Q1)": q3 - q1,
                 "Média": media, "Moda": _texto_moda(modas, not eh_ano(nome)),
                 "Desvio padrão (populacional)": desvio,
                 "CV (%)": desvio / media * 100 if media else "não definido",
                 "Forma da distribuição": _forma(media, q2, desvio)},
        justificativa=[
            f'"{nome}" é {v.tipo_texto}: resumo com medidas de posição e de dispersão '
            "e quartis do box-plot (Q1 e Q3 = medianas das metades).",
            "Desvio padrão populacional (÷ N): a base é um censo do recorte.",
        ],
    )
