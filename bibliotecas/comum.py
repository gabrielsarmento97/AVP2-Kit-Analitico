"""Peças comuns a todo o Kit: erro amigável, resultado padrão e formatação pt-BR."""

from dataclasses import dataclass, field

import pandas as pd


class ErroKit(ValueError):
    """Erro de uso (pedido inválido, filtro vazio, variável errada...).

    O menu mostra só a mensagem, sem o traceback do Python, e volta ao menu.
    """


@dataclass
class Resultado:
    """Saída padrão de toda análise: o menu sabe exibir, exportar e desenhar."""

    titulo: str
    ferramenta: str                 # "simples", "classes", "central", "dispersao",
                                    # "resumo", "cruzada_qq", "cruzada_qn", "cruzada_nn", "contagem"
    variaveis: tuple = ()           # nomes das variáveis analisadas
    unidade: str = ""               # "acidentes", "pessoas" ou "veículos"
    n_validos: int = 0
    ausentes: int = 0
    tabela: pd.DataFrame | None = None
    medidas: dict = field(default_factory=dict)        # nome da medida -> valor
    justificativa: list = field(default_factory=list)  # frases para o relatório
    avisos: list = field(default_factory=list)
    dados: object = None            # dados brutos (para box-plot e dispersão)
    extra: dict = field(default_factory=dict)          # tabelas complementares


def fmt(valor, casas=2):
    """Formata número no padrão brasileiro: 1.234.567,89.

    O arredondamento é só de apresentação (Aula 04); os cálculos usam a
    precisão total. O round do Python segue a regra do par (ABNT NBR 5891).
    """

    if valor is None or (isinstance(valor, float) and pd.isna(valor)):
        return "—"
    if isinstance(valor, (int,)) or (isinstance(valor, float) and float(valor).is_integer() and casas == 0):
        texto = f"{int(valor):,}"
    else:
        texto = f"{round(float(valor), casas):,.{casas}f}"
    return texto.replace(",", "X").replace(".", ",").replace("X", ".")


def fmt_celula(coluna, valor) -> str:
    """Formata uma célula de tabela: colunas com % sempre com 2 casas;
    inteiros sem casas; reais com 2 casas; texto como está."""

    if valor is None or (isinstance(valor, float) and pd.isna(valor)):
        return "—"
    if isinstance(valor, bool) or not isinstance(valor, (int, float)):
        return fmt_valor(valor)
    if "%" in str(coluna):
        return fmt(valor, 2)
    return fmt(int(valor), 0) if float(valor).is_integer() else fmt(valor, 2)


def formatar_tabela(tabela: pd.DataFrame) -> pd.DataFrame:
    """Cópia da tabela com todos os números como texto no padrão brasileiro."""

    exibir = tabela.copy()
    for c in exibir.columns:
        exibir[c] = [fmt_celula(c, v.item() if hasattr(v, "item") else v) for v in exibir[c]]
    exibir.columns = [str(c) for c in exibir.columns]   # nomes de coluna sempre texto
    return exibir


def formatar_medida(valor) -> str:
    if isinstance(valor, bool):
        return str(valor)
    if isinstance(valor, float):
        return fmt(valor, 2)
    if isinstance(valor, int):
        return fmt(valor, 0)
    return str(valor)


def fmt_valor(valor):
    """Formata um valor qualquer de célula: inteiro sem casas, real com 2 casas."""

    if isinstance(valor, bool):
        return str(valor)
    if isinstance(valor, int) or (hasattr(valor, "is_integer") and not isinstance(valor, str) and float(valor).is_integer()):
        return fmt(int(valor), 0)
    if isinstance(valor, float):
        return fmt(valor, 2)
    return str(valor)
