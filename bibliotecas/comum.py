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
    # Colunas de tabela e medidas cujos valores são anos (ex.: "Ano", "Média" do
    # ano de fabricação): exibidos sem ponto de milhar (2017, não 2.017).
    sem_milhar: tuple = ()


def fmt(valor, casas=2, milhar=True):
    """Formata número no padrão brasileiro: 1.234.567,89.

    O arredondamento é só de apresentação (Aula 04); os cálculos usam a
    precisão total. O round do Python segue a regra do par (ABNT NBR 5891).
    milhar=False tira o ponto de milhar, para anos (2017, não 2.017).
    """

    if valor is None or (isinstance(valor, float) and pd.isna(valor)):
        return "—"
    sep = "," if milhar else ""
    if isinstance(valor, (int,)) or (isinstance(valor, float) and float(valor).is_integer() and casas == 0):
        texto = f"{int(valor):{sep}}"
    else:
        texto = f"{round(float(valor), casas):{sep}.{casas}f}"
    return texto.replace(",", "X").replace(".", ",").replace("X", ".")


def fmt_celula(coluna, valor, milhar=True) -> str:
    """Formata uma célula de tabela: colunas com % sempre com 2 casas;
    inteiros sem casas; reais com 2 casas; texto como está."""

    if valor is None or (isinstance(valor, float) and pd.isna(valor)):
        return "—"
    if isinstance(valor, bool) or not isinstance(valor, (int, float)):
        return fmt_valor(valor, milhar)
    if "%" in str(coluna):
        return fmt(valor, 2)
    return fmt(int(valor), 0, milhar) if float(valor).is_integer() else fmt(valor, 2, milhar)


def formatar_tabela(tabela: pd.DataFrame, sem_milhar=()) -> pd.DataFrame:
    """Cópia da tabela com todos os números como texto no padrão brasileiro.

    sem_milhar: nomes das colunas que guardam anos (Resultado.sem_milhar).
    """

    exibir = tabela.copy()
    for c in exibir.columns:
        milhar = str(c) not in sem_milhar
        exibir[c] = [fmt_celula(c, v.item() if hasattr(v, "item") else v, milhar) for v in exibir[c]]
    exibir.columns = [str(c) for c in exibir.columns]   # nomes de coluna sempre texto
    return exibir


def formatar_medida(valor, milhar=True) -> str:
    """milhar=False para medidas que são anos (Resultado.sem_milhar)."""

    if isinstance(valor, bool):
        return str(valor)
    if isinstance(valor, float):
        return fmt(valor, 2, milhar)
    if isinstance(valor, int):
        return fmt(valor, 0, milhar)
    return str(valor)


def fmt_valor(valor, milhar=True):
    """Formata um valor qualquer de célula: inteiro sem casas, real com 2 casas."""

    if isinstance(valor, bool):
        return str(valor)
    if isinstance(valor, int) or (hasattr(valor, "is_integer") and not isinstance(valor, str) and float(valor).is_integer()):
        return fmt(int(valor), 0, milhar)
    if isinstance(valor, float):
        return fmt(valor, 2, milhar)
    return str(valor)
