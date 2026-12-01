"""Kit Analítico — painel no navegador (Streamlit).

Uso (na pasta Kit_Analítico):  .venv/bin/streamlit run app.py
(Windows: .venv\\Scripts\\streamlit run app.py). Abre em http://localhost:8501.

É só outra interface sobre as mesmas peças de bibliotecas/ usadas pelo menu
de terminal (__main__.py): as validações e os resultados são os mesmos.
"""

import io

import pandas as pd
import streamlit as st

from bibliotecas import exportar, frequencia, graficos, medidas
from bibliotecas.base import ANOS, VISOES, BasePRF, aviso_unidade
from bibliotecas.comum import ErroKit, fmt, formatar_medida, formatar_tabela
from bibliotecas.cruzamento import BASES, tabulacao_cruzada
from bibliotecas.variaveis import CONTINUA, INDICADOR, VARIAVEIS, variavel

st.set_page_config(page_title="Kit Analítico — PRF", page_icon="📊", layout="wide")

# Ferramenta -> quais variáveis ela aceita (o seletor só mostra as válidas).
FERRAMENTAS = {
    "Contagem: total de casos": None,
    "Contagem: casos por ano": None,
    "Contagem: indicador 0/1 (ex.: mortos)": lambda v: v.tipo == INDICADOR,
    "Distribuição de frequência simples": lambda v: v.tipo != CONTINUA,
    "Distribuição de frequência em classes": lambda v: v.quantitativa,
    "Tabulação cruzada": lambda v: True,
    "Tendência central (média, mediana, moda)": lambda v: True,
    "Dispersão (amplitude, desvio padrão, CV)": lambda v: v.quantitativa,
    "Resumo completo de uma variável": lambda v: True,
}


# ----------------------------------------------------------------------
# Base e cálculos em cache (a base é lida uma vez por sessão do servidor)
# ----------------------------------------------------------------------
@st.cache_resource(show_spinner="Carregando a base (só na primeira vez; até ~30 s)…")
def carregar_base() -> BasePRF:
    return BasePRF()


def filtro_dict(filtro: tuple) -> dict:
    return {chave: (list(valor) if isinstance(valor, tuple) else valor) for chave, valor in filtro}


@st.cache_data(show_spinner="Calculando…", max_entries=64)
def calcular(visao, filtro, ferramenta, var1, var2, k, base_fr):
    """Executa a análise. Só recebe valores simples, para o cache funcionar."""

    df = carregar_base().visao(visao, **filtro_dict(filtro))
    unidade = VISOES[visao]
    if ferramenta == "Contagem: total de casos":
        res = frequencia.contar_total(df, unidade)
    elif ferramenta == "Contagem: casos por ano":
        res = frequencia.distribuicao_simples(df, "ano", unidade)
    elif ferramenta.startswith("Contagem: indicador"):
        res = frequencia.contar_indicador(df, var1, unidade)
    elif ferramenta.startswith("Distribuição de frequência simples"):
        res = frequencia.distribuicao_simples(df, var1, unidade)
    elif ferramenta.startswith("Distribuição de frequência em classes"):
        res = frequencia.distribuicao_classes(df, var1, unidade, k)
    elif ferramenta == "Tabulação cruzada":
        res = tabulacao_cruzada(df, var1, var2, unidade, base_fr)
    elif ferramenta.startswith("Tendência central"):
        res = medidas.tendencia_central(df, var1, unidade)
    elif ferramenta.startswith("Dispersão"):
        res = medidas.dispersao(df, var1, unidade)
    else:
        res = medidas.resumo(df, var1, unidade)
    aviso = aviso_unidade(visao, res.variaveis)
    if aviso:
        res.avisos.append(aviso)
    return res


@st.cache_data(show_spinner="Gerando o gráfico…", max_entries=64)
def desenhar(visao, filtro, ferramenta, var1, var2, k, base_fr, indice, recorte):
    """Gera o PNG e devolve (bytes, nome do arquivo, justificativa)."""

    res = calcular(visao, filtro, ferramenta, var1, var2, k, base_fr)
    caminho, justificativa = graficos.gerar(res, indice, recorte)
    conteudo = caminho.read_bytes()
    caminho.unlink()   # o app entrega por download; não acumula arquivos em graficos/
    return conteudo, caminho.name, justificativa


def texto_recorte(filtro: dict) -> str:
    partes = []
    if filtro.get("ano"):
        partes.append("ano " + ", ".join(map(str, filtro["ano"])))
    if filtro.get("uf"):
        partes.append("UF " + ", ".join(filtro["uf"]))
    if filtro.get("br"):
        partes.append("BR " + ", ".join(filtro["br"]))
    if filtro.get("vitimas"):
        partes.append("só vítimas")
    return "; ".join(partes) if partes else "base completa (2017–2025)"


def rotulo_variavel(nome: str) -> str:
    v = VARIAVEIS[nome]
    return f"{v.rotulo} — {nome} ({v.tipo_texto})"


# ----------------------------------------------------------------------
# Lateral: visão e filtros
# ----------------------------------------------------------------------
try:
    base = carregar_base()
    acidentes = base.visao("acidentes")
except ErroKit as e:
    st.error(f"Não foi possível carregar a base: {e}")
    st.stop()

st.sidebar.title("📊 Kit Analítico")
st.sidebar.caption("Base PRF 2017–2025 (dados tratados)")
visao = st.sidebar.radio(
    "Visão (unidade de análise)", list(VISOES),
    format_func=lambda v: {"acidentes": "Acidentes — 1 linha por acidente",
                           "pessoas": "Pessoas — 1 linha por pessoa",
                           "veiculos": "Veículos — 1 linha por veículo"}[v])

st.sidebar.subheader("Filtros")
anos = st.sidebar.multiselect("Ano", ANOS, placeholder="Todos os anos")
ufs = st.sidebar.multiselect("UF", sorted(acidentes["uf"].cat.categories), placeholder="Todas as UFs")
brs = st.sidebar.multiselect("BR", sorted(acidentes["br"].cat.categories, key=int), placeholder="Todas as BRs")
vitimas = st.sidebar.checkbox("Só vítimas (exclui testemunhas)", disabled=visao != "pessoas",
                              help="Disponível na visão de pessoas.")

filtro = {}
if anos:
    filtro["ano"] = tuple(anos)
if ufs:
    filtro["uf"] = tuple(ufs)
if brs:
    filtro["br"] = tuple(brs)
if vitimas and visao == "pessoas":
    filtro["vitimas"] = True
filtro_t = tuple(sorted(filtro.items()))
recorte = texto_recorte(filtro)

# ----------------------------------------------------------------------
# Cabeçalho
# ----------------------------------------------------------------------
st.title("Kit Analítico — Base PRF 2017–2025")
try:
    n_casos = len(base.visao(visao, **filtro_dict(filtro_t)))
except ErroKit as e:
    st.error(f"✗ {e}")
    st.stop()

c1, c2, c3 = st.columns(3)
c1.metric("Visão", visao)
c2.metric(f"Casos no recorte ({VISOES[visao]})", fmt(n_casos, 0))
c3.metric("Recorte", recorte if len(recorte) < 30 else "personalizado", help=recorte)
if visao == "pessoas" and not vitimas:
    st.warning("Inclui testemunhas: para análise de vítimas, marque **Só vítimas** na lateral.")

# ----------------------------------------------------------------------
# Ferramenta e variáveis (só as válidas)
# ----------------------------------------------------------------------
st.divider()
ferramenta = st.selectbox("Ferramenta", list(FERRAMENTAS))
aceita = FERRAMENTAS[ferramenta]
disponiveis = base.variaveis_da_visao(visao)
var1 = var2 = None
k = None
base_fr = "linha"

if aceita is not None:
    opcoes = [n for n in disponiveis if aceita(VARIAVEIS[n])]
    if not opcoes:
        st.error("Nenhuma variável desta visão serve para essa ferramenta. Troque a visão.")
        st.stop()
    if ferramenta == "Tabulação cruzada":
        # data_inversa tem ~3.300 datas: o cruzamento seria sempre ilegível.
        opcoes = [n for n in opcoes if n != "data_inversa"]
        a, b = st.columns(2)
        var1 = a.selectbox("1ª variável (linhas)", opcoes, format_func=rotulo_variavel)
        var2 = b.selectbox("2ª variável (colunas)", [n for n in opcoes if n != var1],
                           format_func=rotulo_variavel)
        if not variavel(var1).quantitativa and not variavel(var2).quantitativa:
            base_fr = st.radio("Base da frequência relativa", list(BASES),
                               format_func=lambda b_: {"linha": "Total da linha — compara a 2ª variável entre as categorias da 1ª",
                                                       "coluna": "Total da coluna — compara a 1ª variável entre as categorias da 2ª",
                                                       "total": "Total geral — % de todos os casos em cada combinação"}[b_],
                               horizontal=False)
    else:
        var1 = st.selectbox("Variável (só as válidas para esta ferramenta)", opcoes, format_func=rotulo_variavel)
    if ferramenta.startswith("Distribuição de frequência em classes"):
        k_txt = st.number_input("Número de classes (0 = automático: k = √n, de 5 a 20)", 0, 50, 0)
        k = int(k_txt) or None

# ----------------------------------------------------------------------
# Resultado
# ----------------------------------------------------------------------
try:
    res = calcular(visao, filtro_t, ferramenta, var1, var2, k, base_fr)
except ErroKit as e:
    st.error(f"✗ {e}")
    st.stop()
except Exception as e:   # rede de segurança: mostra a mensagem em vez de quebrar a página
    st.error(f"Erro inesperado: {type(e).__name__}: {e}")
    st.stop()

st.subheader(res.titulo)
st.caption(f"Unidade: {res.unidade} · n válido = {fmt(res.n_validos, 0)} · ausentes = {fmt(res.ausentes, 0)} · Recorte: {recorte}")
for aviso in res.avisos:
    st.warning(aviso)

esquerda, direita = st.columns([1, 1])
with esquerda:
    if res.tabela is not None:
        st.dataframe(formatar_tabela(res.tabela, res.sem_milhar), hide_index=True, width="stretch")
    if "percentual" in res.extra:
        st.markdown(f"**Frequência relativa (%) sobre o {BASES[res.extra['base']]}**")
        st.dataframe(formatar_tabela(res.extra["percentual"], res.sem_milhar), hide_index=True, width="stretch")
    if "por_categoria" in res.extra:
        st.markdown("**Resumo por categoria**")
        st.dataframe(formatar_tabela(res.extra["por_categoria"], res.sem_milhar), hide_index=True, width="stretch")
    if res.medidas:
        st.dataframe(pd.DataFrame({"Medida": list(res.medidas),
                                   "Valor": [formatar_medida(v, k not in res.sem_milhar)
                                             for k, v in res.medidas.items()]}),
                     hide_index=True, width="stretch")

with direita:
    lista = graficos.opcoes(res)
    if lista:
        indice = st.selectbox("Gráfico (só os adequados; o primeiro é o recomendado)",
                              range(len(lista)), format_func=lambda i: lista[i][0]
                              + ("  (recomendado)" if i == 0 else ""))
        try:
            imagem, nome_png, justificativa_grafico = desenhar(
                visao, filtro_t, ferramenta, var1, var2, k, base_fr, indice, recorte)
            st.image(imagem, width="stretch")
            st.caption(justificativa_grafico)
            st.download_button("⬇ Baixar gráfico (PNG)", imagem, file_name=nome_png, mime="image/png")
        except ErroKit as e:
            st.error(f"✗ {e}")
        except Exception as e:   # rede de segurança também no gráfico
            st.error(f"Erro inesperado ao gerar o gráfico: {type(e).__name__}: {e}")
    else:
        st.info("Não há gráfico adequado para este resultado.")

st.markdown("**Justificativa técnica (para o relatório)**")
st.info("\n".join(f"- {j}" for j in res.justificativa))

buffer = io.BytesIO()
exportar.excel(res, recorte, buffer)
st.download_button("⬇ Baixar tabela e justificativa (Excel)", buffer.getvalue(),
                   file_name=exportar.nome_arquivo(res, "xlsx"),
                   mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
