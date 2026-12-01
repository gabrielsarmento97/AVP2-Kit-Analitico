"""Mapa de tipos das variáveis de análise da base PRF tratada.

Fonte única do tipo estatístico de cada variável (Aula 02), usada por todas
as peças do Kit: carga, distribuições de frequência, medidas e gráficos.
Os tipos foram tirados de ``dicionario_dados.md``.

O Python não descobre sozinho o tipo estatístico: ``br`` é número, mas é
qualitativa nominal (código da rodovia); ``estado_fisico`` é texto, mas é
ordinal; ``ano`` é número, mas é tempo. Por isso o tipo é declarado aqui.

Ficam de fora os identificadores (id, pesid, id_veiculo), as colunas
``*_original`` e as colunas auxiliares de auditoria.
"""

from dataclasses import dataclass

from .comum import ErroKit

# Tipos possíveis (Aula 02), mais "tempo" (série temporal) e "indicador" (0/1).
NOMINAL = "nominal"        # qualitativa sem ordem
ORDINAL = "ordinal"        # qualitativa com ordem natural
DISCRETA = "discreta"      # quantitativa por contagem (valores inteiros)
CONTINUA = "continua"      # quantitativa em intervalo contínuo
TEMPO = "tempo"            # ano ou data: eixo de série temporal
INDICADOR = "indicador"    # 0/1; a soma é a contagem de casos

TIPOS = (NOMINAL, ORDINAL, DISCRETA, CONTINUA, TEMPO, INDICADOR)
QUALITATIVOS = (NOMINAL, ORDINAL, INDICADOR)
QUANTITATIVOS = (DISCRETA, CONTINUA)

# Tipo por extenso, para mensagens e justificativas.
TIPO_TEXTO = {
    NOMINAL: "qualitativa nominal", ORDINAL: "qualitativa ordinal",
    DISCRETA: "quantitativa discreta", CONTINUA: "quantitativa contínua",
    # Tempo não é um tipo da Aula 02 (ano é quantitativa discreta); o texto
    # diz para que a variável serve: marcar o período da série temporal.
    TEMPO: "marcador de tempo, eixo da série temporal (não se calcula média)", INDICADOR: "indicador 0/1 (qualitativa)",
}

# Arquivos de origem em Base_tratada/dados_revisados/.
ACIDENTES = "acidentes"
PESSOAS = "pessoas"
VEICULOS = "veiculos"
CAUSAS = "causas_acidente"
TIPOS_ACIDENTE = "tipos_acidente"


@dataclass(frozen=True)
class Variavel:
    """Descrição de uma variável. frozen=True: não pode ser alterada sem querer."""

    tipo: str            # um dos TIPOS
    rotulo: str          # texto usado em títulos, eixos e tabelas
    tabela: str          # arquivo de origem em dados_revisados/
    unidade: str = ""    # ex.: "anos", "km"; vazio quando não se aplica
    ordem: tuple = ()    # só para ordinais: categorias na ordem natural

    def __post_init__(self):
        # Erro já na importação se alguém digitar um tipo inexistente.
        if self.tipo not in TIPOS:
            raise ErroKit(f"Tipo inválido: {self.tipo!r}. Use um de {TIPOS}.")

    @property
    def tipo_texto(self) -> str:
        return TIPO_TEXTO[self.tipo]

    @property
    def quantitativa(self) -> bool:
        return self.tipo in QUANTITATIVOS

    @property
    def qualitativa(self) -> bool:
        return self.tipo in QUALITATIVOS


VARIAVEIS = {
    # ------------------------------------------------------------------
    # Acidente (acidentes.csv) — uma linha por acidente
    # ------------------------------------------------------------------
    "ano": Variavel(TEMPO, "Ano", ACIDENTES),
    "data_inversa": Variavel(TEMPO, "Data", ACIDENTES),
    "dia_semana": Variavel(ORDINAL, "Dia da semana", ACIDENTES, ordem=(
        "segunda-feira", "terça-feira", "quarta-feira", "quinta-feira",
        "sexta-feira", "sábado", "domingo")),
    # Convertido na carga para horas decimais (18h30 = 18,5), para poder ir a classes.
    "horario": Variavel(CONTINUA, "Horário", ACIDENTES, "horas"),
    "uf": Variavel(NOMINAL, "UF", ACIDENTES),
    "br": Variavel(NOMINAL, "Rodovia (BR)", ACIDENTES),
    "km": Variavel(CONTINUA, "Quilômetro", ACIDENTES, "km"),
    "municipio": Variavel(NOMINAL, "Município", ACIDENTES),
    "classificacao_acidente": Variavel(ORDINAL, "Classificação do acidente", ACIDENTES, ordem=(
        "Sem Vítimas", "Com Vítimas Feridas", "Com Vítimas Fatais")),
    "fase_dia": Variavel(ORDINAL, "Fase do dia", ACIDENTES, ordem=(
        "Amanhecer", "Pleno dia", "Anoitecer", "Plena Noite")),
    "sentido_via": Variavel(NOMINAL, "Sentido da via", ACIDENTES),
    "condicao_metereologica": Variavel(NOMINAL, "Condição meteorológica", ACIDENTES),
    "tipo_pista": Variavel(ORDINAL, "Tipo de pista", ACIDENTES, ordem=(
        "Simples", "Dupla", "Múltipla")),
    "tracado_via": Variavel(NOMINAL, "Traçado da via (combinação)", ACIDENTES),
    "uso_solo": Variavel(NOMINAL, "Área urbana (Sim) ou rural (Não)", ACIDENTES),
    "latitude": Variavel(CONTINUA, "Latitude", ACIDENTES, "graus"),
    "longitude": Variavel(CONTINUA, "Longitude", ACIDENTES, "graus"),
    "regional": Variavel(NOMINAL, "Regional da PRF", ACIDENTES),
    "delegacia": Variavel(NOMINAL, "Delegacia da PRF", ACIDENTES),
    "uop": Variavel(NOMINAL, "Unidade operacional da PRF", ACIDENTES),

    # Traçado da via: um indicador por termo (preferir a tracado_via).
    "tem_reta": Variavel(INDICADOR, "Reta", ACIDENTES),
    "tem_curva": Variavel(INDICADOR, "Curva", ACIDENTES),
    "tem_declive": Variavel(INDICADOR, "Declive", ACIDENTES),
    "tem_aclive": Variavel(INDICADOR, "Aclive", ACIDENTES),
    "tem_intersecao_de_vias": Variavel(INDICADOR, "Interseção de vias", ACIDENTES),
    "tem_viaduto": Variavel(INDICADOR, "Viaduto", ACIDENTES),
    "tem_ponte": Variavel(INDICADOR, "Ponte", ACIDENTES),
    "tem_tunel": Variavel(INDICADOR, "Túnel", ACIDENTES),
    "tem_rotatoria": Variavel(INDICADOR, "Rotatória", ACIDENTES),
    "tem_em_obras": Variavel(INDICADOR, "Em obras", ACIDENTES),
    "tem_desvio_temporario": Variavel(INDICADOR, "Desvio temporário", ACIDENTES),
    "tem_retorno_regulamentado": Variavel(INDICADOR, "Retorno regulamentado", ACIDENTES),

    # ------------------------------------------------------------------
    # Causa (causas_acidente.csv) — uma linha por causa do acidente
    # ------------------------------------------------------------------
    "causa_acidente_padronizada": Variavel(NOMINAL, "Causa do acidente", CAUSAS),
    "causa_grupo": Variavel(NOMINAL, "Grupo de causa (G01–G16)", CAUSAS),
    "causa_principal": Variavel(NOMINAL, "Causa principal", CAUSAS),

    # ------------------------------------------------------------------
    # Tipo (tipos_acidente.csv) — uma linha por tipo do acidente
    # ------------------------------------------------------------------
    "tipo_acidente": Variavel(NOMINAL, "Tipo de acidente", TIPOS_ACIDENTE),
    "tipo_grupo": Variavel(NOMINAL, "Grupo de tipo (T00–T16)", TIPOS_ACIDENTE),
    # Ordinal numérica (1 = primeiro evento): a ordem é a dos próprios números.
    "ordem_tipo_acidente": Variavel(ORDINAL, "Ordem do tipo no acidente", TIPOS_ACIDENTE),

    # ------------------------------------------------------------------
    # Pessoa (pessoas.csv) — uma linha por pessoa
    # ------------------------------------------------------------------
    "tipo_envolvido": Variavel(NOMINAL, "Tipo de envolvido", PESSOAS),
    "estado_fisico": Variavel(ORDINAL, "Estado físico", PESSOAS, ordem=(
        "Ileso", "Lesões Leves", "Lesões Graves", "Óbito")),
    "idade": Variavel(DISCRETA, "Idade", PESSOAS, "anos"),
    "sexo": Variavel(NOMINAL, "Sexo", PESSOAS),
    "ilesos": Variavel(INDICADOR, "Ileso", PESSOAS),
    "feridos_leves": Variavel(INDICADOR, "Ferido leve", PESSOAS),
    "feridos_graves": Variavel(INDICADOR, "Ferido grave", PESSOAS),
    "mortos": Variavel(INDICADOR, "Óbito", PESSOAS),
    "situacao_veiculo": Variavel(NOMINAL, "Vínculo com veículo", PESSOAS),
    "incluir_analise_vitimas": Variavel(INDICADOR, "Entra na análise de vítimas", PESSOAS),
    "condutor_menor_14": Variavel(INDICADOR, "Condutor com menos de 14 anos", PESSOAS),

    # ------------------------------------------------------------------
    # Veículo (veiculos.csv) — uma linha por veículo
    # ------------------------------------------------------------------
    "tipo_veiculo": Variavel(NOMINAL, "Tipo de veículo", VEICULOS),
    "fabricante_padronizado": Variavel(NOMINAL, "Fabricante", VEICULOS),
    "marca": Variavel(NOMINAL, "Marca/modelo", VEICULOS),
    "ano_fabricacao_veiculo": Variavel(DISCRETA, "Ano de fabricação", VEICULOS, "ano"),
    "idade_frota": Variavel(DISCRETA, "Idade do veículo", VEICULOS, "anos"),
}


# Nomes dos grupos de causa e de tipo (TDE2, Bloco 5). Na carga, o código vira
# "G01 – Atenção e reação do condutor", para tabelas e gráficos se explicarem
# sozinhos. Os nomes de causa são descritivos, resumidos dos rótulos de cada
# grupo (dicionario_dados.md, seção 8); os de tipo vêm dos próprios rótulos (seção 9).
NOMES_GRUPOS = {
    "G01": "Atenção e reação do condutor",
    "G02": "Velocidade",
    "G03": "Distância, manobras e ultrapassagem",
    "G04": "Álcool e substâncias (condutor)",
    "G05": "Condição física do condutor",
    "G06": "Desobediência às normas (condutor)",
    "G07": "Pedestre",
    "G08": "Falhas mecânicas",
    "G09": "Iluminação e visibilidade",
    "G10": "Condições da via",
    "G11": "Sinalização",
    "G12": "Animais na pista",
    "G13": "Fenômenos da natureza",
    "G14": "Carga",
    "G15": "Agressão externa",
    "G16": "Saúde mental",
    "T00": "Não informado",
    "T01": "Colisão traseira",
    "T02": "Saída de leito carroçável",
    "T03": "Colisão lateral",
    "T04": "Colisão transversal",
    "T05": "Colisão frontal",
    "T06": "Colisão com objeto",
    "T07": "Capotamento",
    "T08": "Tombamento",
    "T09": "Queda de ocupante de veículo",
    "T10": "Atropelamento de pedestre",
    "T11": "Atropelamento de animal",
    "T12": "Engavetamento",
    "T13": "Derramamento de carga",
    "T14": "Incêndio",
    "T15": "Danos eventuais / eventos atípicos",
    "T16": "Sinistro pessoal de trânsito",
}
GRUPOS = ("causa_grupo", "tipo_grupo")

# Variáveis cujos valores são anos: exibidas sem ponto de milhar (2017, não 2.017).
ESCALA_ANO = ("ano", "ano_fabricacao_veiculo")


def eh_ano(nome: str) -> bool:
    return nome in ESCALA_ANO


def variavel(nome: str) -> Variavel:
    """Devolve a descrição da variável, com erro claro se o nome não existir."""

    try:
        return VARIAVEIS[nome]
    except KeyError:
        # Sugere nomes parecidos para corrigir digitação com pressa.
        parecidas = [n for n in VARIAVEIS if nome.lower() in n or n in nome.lower()]
        dica = f" Você quis dizer: {', '.join(parecidas)}?" if parecidas else ""
        raise ErroKit(f"Variável {nome!r} não está no mapa de tipos.{dica}") from None


def conferir_colunas(tabela: str, colunas) -> None:
    """Confere se todas as variáveis mapeadas para a tabela existem nas colunas.

    Chamada pela carga da base: um nome errado no mapa dá erro na carga,
    e não no meio de uma resposta.
    """

    faltando = [n for n, v in VARIAVEIS.items() if v.tabela == tabela and n not in colunas]
    if faltando:
        raise ErroKit(f"Colunas do mapa ausentes em {tabela}.csv: {faltando}")
