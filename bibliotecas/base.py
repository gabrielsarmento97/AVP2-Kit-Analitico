"""Acesso aos dados: carga da base PRF tratada e as três visões de análise.

Única peça do Kit que lê os arquivos da base. Todas as outras recebem daqui
uma tabela pronta, com uma linha por caso de uma única unidade:

- acidentes(): uma linha por acidente, com a causa principal e o tipo principal;
- pessoas():   uma linha por pessoa, com os dados do acidente e o tipo do veículo;
- veiculos():  uma linha por veículo, com os dados do acidente.

As junções levam sempre a informação do "um" (acidente) para o "muitos"
(pessoas, veículos), nunca o contrário. O pandas confere isso com
validate="many_to_one": se uma junção duplicar linhas, dá erro na hora.
"""

from pathlib import Path

import pandas as pd

from .comum import ErroKit
from .variaveis import (
    ACIDENTES, CAUSAS, CONTINUA, DISCRETA, GRUPOS, INDICADOR, NOMES_GRUPOS, NOMINAL,
    ORDINAL, PESSOAS, TEMPO, TIPOS_ACIDENTE, VARIAVEIS, VEICULOS, conferir_colunas,
)

# Base_tratada/dados_revisados, a partir de Kit_Analítico/bibliotecas/base.py.
DADOS = Path(__file__).resolve().parents[2] / "Base_tratada" / "dados_revisados"
ANOS = tuple(range(2017, 2026))

# Nome da visão -> unidade de análise (usada em todas as saídas).
VISOES = {"acidentes": "acidentes", "pessoas": "pessoas", "veiculos": "veículos"}


def _converter(serie: pd.Series, nome: str) -> pd.Series:
    """Converte uma coluna lida como texto para o tipo do mapa (variaveis.py)."""

    v = VARIAVEIS[nome]
    if nome == "horario":
        # "18:30:00" -> 18,5 horas: o horário vira quantitativo contínuo.
        partes = serie.str.split(":", expand=True).astype(float)
        return partes[0] + partes[1] / 60
    if nome == "data_inversa":
        return pd.to_datetime(serie, format="%Y-%m-%d")
    if nome == "ano":
        return serie.astype(int)
    if v.tipo in (DISCRETA, CONTINUA, INDICADOR):
        return pd.to_numeric(serie)
    if v.tipo == ORDINAL and v.ordem:
        # Categorias ordenadas: tabelas e gráficos saem na ordem natural.
        return pd.Categorical(serie, categories=v.ordem, ordered=True)
    if v.tipo == ORDINAL:
        return pd.to_numeric(serie)          # ordinal numérica (ordem_tipo_acidente)
    if nome in GRUPOS:
        # "G01" -> "G01 – Atenção e reação do condutor" (código desconhecido fica como está).
        serie = serie.map(lambda c: f"{c} – {NOMES_GRUPOS[c]}" if c in NOMES_GRUPOS else c)
    if v.tipo in (NOMINAL, TEMPO):
        return serie.astype("category")      # category economiza muita memória
    return serie


def _conferir_unidade(df: pd.DataFrame, chave: list, esperado: int, unidade: str) -> None:
    """Garante que a visão continua com uma linha por caso depois das junções."""

    if len(df) != esperado or df.duplicated(chave).any():
        raise ErroKit(f"A visão de {unidade} perdeu a unidade de análise "
                      f"({len(df)} linhas, esperado {esperado}). Avise quem mantém o Kit.")


class BasePRF:
    """Guarda a base carregada: cada arquivo é lido uma única vez por sessão."""

    def __init__(self, pasta: Path = DADOS):
        self.pasta = Path(pasta)
        if not self.pasta.is_dir():
            raise ErroKit(f"Pasta da base não encontrada: {self.pasta}")
        self._tabelas = {}   # arquivo -> DataFrame já convertido
        self._visoes = {}    # visão -> DataFrame completo (sem filtro)

    # ------------------------------------------------------------------
    # Leitura dos arquivos
    # ------------------------------------------------------------------
    def _ler(self, tabela: str, chaves: tuple) -> pd.DataFrame:
        if tabela in self._tabelas:
            return self._tabelas[tabela]
        arquivo = self.pasta / f"{tabela}.csv"
        if not arquivo.exists():
            raise ErroKit(f"Arquivo não encontrado: {arquivo}")
        cabecalho = pd.read_csv(arquivo, sep=";", nrows=0).columns
        conferir_colunas(tabela, cabecalho)
        # Só as chaves e as variáveis do mapa que pertencem a esta tabela.
        colunas = list(chaves) + [n for n, v in VARIAVEIS.items()
                                  if v.tabela == tabela and n not in chaves]
        # Tudo como texto; só o campo vazio é ausente (identificadores ficam texto).
        df = pd.read_csv(arquivo, sep=";", usecols=colunas, dtype=str,
                         keep_default_na=False, na_values=[""])
        for nome in colunas:
            if nome in VARIAVEIS:
                df[nome] = _converter(df[nome], nome)
        self._tabelas[tabela] = df
        return df

    def _acidentes_completos(self) -> pd.DataFrame:
        if "acidentes" in self._visoes:
            return self._visoes["acidentes"]
        acidentes = self._ler(ACIDENTES, ("ano", "id"))

        # Causa principal: exatamente uma por acidente (verificado no TDE2).
        causas = self._ler(CAUSAS, ("ano", "id"))
        principal = causas[causas["causa_principal"] == "Sim"].drop(columns="causa_principal")

        # Tipo principal: o de menor ordem (3 acidentes não têm a ordem 1).
        tipos = self._ler(TIPOS_ACIDENTE, ("ano", "id"))
        primeiro = (tipos.sort_values("ordem_tipo_acidente")
                    .drop_duplicates(["ano", "id"])
                    .drop(columns="ordem_tipo_acidente"))

        visao = (acidentes
                 .merge(principal, on=["ano", "id"], how="left", validate="one_to_one")
                 .merge(primeiro, on=["ano", "id"], how="left", validate="one_to_one"))
        _conferir_unidade(visao, ["ano", "id"], len(acidentes), "acidentes")
        self._visoes["acidentes"] = visao
        return visao

    def _envolvimentos(self) -> pd.DataFrame:
        return self._ler("envolvimentos", ("ano", "id", "pesid", "id_veiculo"))

    def _pessoas_completas(self) -> pd.DataFrame:
        if "pessoas" in self._visoes:
            return self._visoes["pessoas"]
        pessoas = self._ler(PESSOAS, ("ano", "pesid"))
        # Cada pessoa pertence a 1 acidente e a no máximo 1 veículo.
        elo = (self._envolvimentos().dropna(subset=["pesid"])
               [["ano", "pesid", "id", "id_veiculo"]].drop_duplicates(["ano", "pesid"]))
        veiculos = self._ler(VEICULOS, ("ano", "id_veiculo"))[["ano", "id_veiculo", "tipo_veiculo"]]
        visao = (pessoas
                 .merge(elo, on=["ano", "pesid"], how="left", validate="one_to_one")
                 .merge(self._acidentes_completos(), on=["ano", "id"], how="left",
                        validate="many_to_one")
                 .merge(veiculos, on=["ano", "id_veiculo"], how="left", validate="many_to_one"))
        _conferir_unidade(visao, ["ano", "pesid"], len(pessoas), "pessoas")
        self._visoes["pessoas"] = visao
        return visao

    def _veiculos_completos(self) -> pd.DataFrame:
        if "veiculos" in self._visoes:
            return self._visoes["veiculos"]
        veiculos = self._ler(VEICULOS, ("ano", "id_veiculo"))
        # Cada veículo pertence a 1 acidente.
        elo = (self._envolvimentos().dropna(subset=["id_veiculo"])
               [["ano", "id_veiculo", "id"]].drop_duplicates(["ano", "id_veiculo"]))
        visao = (veiculos
                 .merge(elo, on=["ano", "id_veiculo"], how="left", validate="one_to_one")
                 .merge(self._acidentes_completos(), on=["ano", "id"], how="left",
                        validate="many_to_one"))
        _conferir_unidade(visao, ["ano", "id_veiculo"], len(veiculos), "veículos")
        self._visoes["veiculos"] = visao
        return visao

    # ------------------------------------------------------------------
    # Interface usada pelo menu e pelas análises
    # ------------------------------------------------------------------
    def visao(self, nome: str, ano=None, uf=None, br=None, vitimas=False) -> pd.DataFrame:
        """Devolve a visão pedida, já filtrada pelo recorte.

        ano, uf e br aceitam um valor ou uma lista. vitimas=True (só em
        pessoas) exclui as testemunhas, como pede a análise de vítimas.
        """

        montar = {"acidentes": self._acidentes_completos,
                  "pessoas": self._pessoas_completas,
                  "veiculos": self._veiculos_completos}
        if nome not in montar:
            raise ErroKit(f"Visão {nome!r} não existe. Use: {', '.join(montar)}.")
        df = montar[nome]()

        if ano is not None:
            anos = _lista(ano)
            try:
                anos = [int(a) for a in anos]
            except ValueError:
                raise ErroKit("Ano deve ser um número, ex.: 2024.") from None
            fora = [a for a in anos if a not in ANOS]
            if fora:
                raise ErroKit(f"Ano fora da base: {fora}. A base vai de 2017 a 2025.")
            df = df[df["ano"].isin(anos)]
        if uf is not None:
            ufs = [str(u).strip().upper() for u in _lista(uf)]
            validas = set(df["uf"].cat.categories)
            fora = [u for u in ufs if u not in validas]
            if fora:
                raise ErroKit(f"UF inexistente: {fora}. Use a sigla, ex.: MG, SP.")
            df = df[df["uf"].isin(ufs)]
        if br is not None:
            brs = [str(b).strip().upper().replace("BR", "").strip("- ") for b in _lista(br)]
            validas = set(df["br"].cat.categories)
            fora = [b for b in brs if b not in validas]
            if fora:
                raise ErroKit(f"BR inexistente na base: {fora}. Use o número, ex.: 116.")
            df = df[df["br"].isin(brs)]
        if vitimas:
            if nome != "pessoas":
                raise ErroKit("O filtro de vítimas só existe na visão de pessoas.")
            df = df[df["incluir_analise_vitimas"] == 1]

        if df.empty:
            raise ErroKit("Nenhum caso no recorte escolhido. Revise o filtro.")
        return df

    def variaveis_da_visao(self, nome: str) -> list:
        """Variáveis do mapa de tipos disponíveis na visão, na ordem do mapa."""

        colunas = set(self.visao(nome).columns)
        return [n for n in VARIAVEIS if n in colunas]


def aviso_unidade(visao: str, variaveis) -> str | None:
    """Aviso para variável do acidente numa visão de pessoas ou veículos.

    Cada acidente passa a pesar pelo número de pessoas/veículos: correto se a
    pergunta é sobre pessoas/veículos, errado se é sobre acidentes.
    """

    if visao == "acidentes":
        return None
    do_acidente = [n for n in variaveis
                   if VARIAVEIS[n].tabela in (ACIDENTES, CAUSAS, TIPOS_ACIDENTE)]
    if not do_acidente:
        return None
    unidade = VISOES[visao]
    return (f"{', '.join(do_acidente)} é característica do acidente, aqui contada por {unidade} "
            f"(cada acidente pesa pelo número de {unidade}). Se a pergunta é sobre acidentes, "
            "use a visão acidentes.")


def _lista(valor) -> list:
    """Aceita um valor único ou uma lista/tupla e devolve sempre uma lista."""

    return list(valor) if isinstance(valor, (list, tuple, set)) else [valor]
