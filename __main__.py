"""Kit Analítico — menu interativo de consulta à base PRF tratada.

Uso (na pasta Kit_Analítico):  .venv/bin/python __main__.py

O menu só oferece o que é válido para cada ferramenta (ex.: dispersão lista só
variáveis quantitativas), toda entrada errada é perguntada de novo e qualquer
erro vira mensagem: o programa nunca termina com erro técnico no meio do uso.
As peças de cálculo ficam em bibliotecas/; este arquivo só conversa com o usuário.
"""

import os
import sys
from datetime import datetime
from pathlib import Path

import pandas as pd

from bibliotecas import frequencia, graficos, medidas
from bibliotecas.base import ANOS, VISOES, BasePRF
from bibliotecas.comum import ErroKit, Resultado, fmt, fmt_valor
from bibliotecas.cruzamento import BASES, tabulacao_cruzada
from bibliotecas.variaveis import CONTINUA, INDICADOR, VARIAVEIS, variavel

PASTA_TABELAS = Path(__file__).resolve().parent / "tabelas"
MAX_LINHAS_TELA = 40   # tabelas maiores são cortadas na tela (completas no Excel)


class Voltar(Exception):
    """O usuário digitou 0 para voltar ao menu principal."""


# ======================================================================
# Entrada do usuário (nunca quebra: pergunta de novo até ser válida)
# ======================================================================
def ler(texto: str) -> str:
    try:
        return input(texto).strip()
    except EOFError:
        print()
        sys.exit(0)


def limpar_tela():
    """Limpa o terminal (cls no Windows, clear no Linux/macOS).

    Só limpa num terminal interativo: com a saída redirecionada para arquivo
    (testes), não faz nada.
    """

    if sys.stdout.isatty():
        os.system("cls" if os.name == "nt" else "clear")


def pausar():
    """Segura a mensagem na tela até o usuário ler (antes da próxima limpeza)."""

    ler("\nPressione Enter para voltar ao menu…")


def escolher(titulo: str, opcoes: list, padrao=None, voltar=True):
    """Mostra opções numeradas e devolve o valor escolhido.

    opcoes: lista de (texto, valor). Aceita o número; Enter usa o padrão (índice).
    """

    print(f"\n{titulo}")
    for i, (texto, _) in enumerate(opcoes, 1):
        marca = "  (recomendado)" if padrao is not None and i - 1 == padrao else ""
        print(f" {i:>2}. {texto}{marca}")
    if voltar:
        print("  0. Voltar")
    dica = f" [Enter = {padrao + 1}]" if padrao is not None else ""
    while True:
        resposta = ler(f"Escolha{dica}: ")
        if resposta == "" and padrao is not None:
            return opcoes[padrao][1]
        if resposta == "0" and voltar:
            raise Voltar
        if resposta.isdigit() and 1 <= int(resposta) <= len(opcoes):
            return opcoes[int(resposta) - 1][1]
        print(f"  ✗ Opção inválida. Digite um número de 1 a {len(opcoes)}"
              + (" ou 0 para voltar." if voltar else "."))


def confirmar(texto: str) -> bool:
    while True:
        r = ler(f"{texto} (s/n): ").lower()
        if r in ("s", "sim"):
            return True
        if r in ("n", "nao", "não", ""):
            return False
        print("  ✗ Responda s ou n.")


# ======================================================================
# Exibição dos resultados
# ======================================================================
def _celula(coluna: str, valor) -> str:
    if isinstance(valor, float) and pd.isna(valor):
        return "—"
    if isinstance(valor, (float, int)) and ("%" in str(coluna) or isinstance(valor, float)):
        return fmt(valor, 2) if not (isinstance(valor, int) or float(valor).is_integer()) or "%" in str(coluna) else fmt(int(valor), 0)
    return fmt_valor(valor)


def mostrar_tabela(tabela: pd.DataFrame, titulo: str = "") -> None:
    if titulo:
        print(f"\n  {titulo}")
    exibir = tabela.copy()
    for c in exibir.columns:
        exibir[c] = [_celula(c, v) for v in exibir[c]]
    if len(exibir) > MAX_LINHAS_TELA:
        print(exibir.head(MAX_LINHAS_TELA).to_string(index=False))
        print(f"  … {len(exibir) - MAX_LINHAS_TELA} linhas não mostradas (salve em Excel para ver tudo).")
    else:
        print(exibir.to_string(index=False))


def mostrar(res: Resultado) -> None:
    print("\n" + "─" * 78)
    print(f"  {res.titulo}")
    print(f"  Unidade: {res.unidade} | n válido = {fmt(res.n_validos, 0)} | ausentes = {fmt(res.ausentes, 0)}")
    print("─" * 78)
    if res.tabela is not None:
        mostrar_tabela(res.tabela)
    if "percentual" in res.extra:
        base = BASES[res.extra["base"]]
        mostrar_tabela(res.extra["percentual"], f"Frequência relativa (%) sobre o {base}:")
    if "por_categoria" in res.extra:
        mostrar_tabela(res.extra["por_categoria"], "Resumo por categoria:")
    if res.medidas:
        largura = max(len(k) for k in res.medidas)
        for k, v in res.medidas.items():
            texto = fmt(v, 2) if isinstance(v, float) else (fmt(v, 0) if isinstance(v, int) else str(v))
            print(f"  {k:<{largura}} : {texto}")
    if res.avisos:
        print()
        for a in res.avisos:
            print(f"  ⚠ {a}")
    print("\n  Justificativa técnica (para o relatório):")
    for j in res.justificativa:
        print(f"   · {j}")


def salvar_excel(res: Resultado, recorte: str) -> Path:
    PASTA_TABELAS.mkdir(exist_ok=True)
    nome = f"{datetime.now():%Y%m%d_%H%M%S}_{res.ferramenta}_{'_x_'.join(res.variaveis) or 'total'}.xlsx"
    caminho = PASTA_TABELAS / nome
    with pd.ExcelWriter(caminho) as xlsx:
        info = pd.DataFrame({"Campo": ["Análise", "Recorte", "Unidade", "n válido", "Ausentes"],
                             "Valor": [res.titulo, recorte, res.unidade, res.n_validos, res.ausentes]})
        info.to_excel(xlsx, sheet_name="Resumo", index=False)
        if res.tabela is not None:
            res.tabela.to_excel(xlsx, sheet_name="Tabela", index=False)
        for chave, aba in (("percentual", "Percentual"), ("por_categoria", "Por categoria")):
            if chave in res.extra:
                res.extra[chave].to_excel(xlsx, sheet_name=aba, index=False)
        if res.medidas:
            pd.DataFrame(list(res.medidas.items()), columns=["Medida", "Valor"]).to_excel(
                xlsx, sheet_name="Medidas", index=False)
        pd.DataFrame({"Justificativa técnica": res.justificativa + [f"Aviso: {a}" for a in res.avisos]}
                     ).to_excel(xlsx, sheet_name="Justificativa", index=False)
    return caminho


# ======================================================================
# Sessão: guarda a base carregada, a visão e o filtro atuais
# ======================================================================
class Sessao:
    def __init__(self):
        print("Carregando o Kit…")
        self.base = BasePRF()
        self.visao = "acidentes"
        self.filtro = {}            # ano, uf, br, vitimas

    @property
    def unidade(self) -> str:
        return VISOES[self.visao]

    def dados(self) -> pd.DataFrame:
        return self.base.visao(self.visao, **self.filtro)

    def recorte(self) -> str:
        partes = []
        if "ano" in self.filtro:
            partes.append("ano " + ", ".join(map(str, self.filtro["ano"])))
        if "uf" in self.filtro:
            partes.append("UF " + ", ".join(self.filtro["uf"]))
        if "br" in self.filtro:
            partes.append("BR " + ", ".join(map(str, self.filtro["br"])))
        if self.filtro.get("vitimas"):
            partes.append("só vítimas")
        return "; ".join(partes) if partes else "base completa (2017–2025)"

    def escolher_variavel(self, titulo: str, aceita, padrao=None) -> str:
        """Lista só as variáveis da visão que passam no teste `aceita`."""

        nomes = [n for n in self.base.variaveis_da_visao(self.visao) if aceita(VARIAVEIS[n])]
        if not nomes:
            raise ErroKit("Nenhuma variável desta visão serve para essa ferramenta. Troque a visão.")
        opcoes = [(f"{n:<28} {VARIAVEIS[n].rotulo} — {VARIAVEIS[n].tipo_texto}", n) for n in nomes]
        return escolher(f"{titulo} (visão: {self.visao})", opcoes)


# ======================================================================
# Opções do menu
# ======================================================================
def opcao_visao(s: Sessao):
    s.visao = escolher("Visão (unidade de análise):", [
        ("Acidentes — uma linha por acidente", "acidentes"),
        ("Pessoas — uma linha por pessoa (vítimas, condutores…)", "pessoas"),
        ("Veículos — uma linha por veículo", "veiculos")])
    if s.visao != "pessoas":
        s.filtro.pop("vitimas", None)
    print(f"\nCarregando a visão de {s.unidade}… (só na primeira vez)")
    s.dados()


def _ler_anos(texto: str) -> list:
    anos = []
    for parte in texto.replace(" ", "").split(","):
        if "-" in parte:
            ini, fim = parte.split("-")
            anos.extend(range(int(ini), int(fim) + 1))
        elif parte:
            anos.append(int(parte))
    return anos


def opcao_filtro(s: Sessao):
    acao = escolher("Filtro do recorte:", [
        ("Ano (ex.: 2024 | 2023,2024 | 2020-2025)", "ano"), ("UF (ex.: MG | MG,SP)", "uf"),
        ("BR (ex.: 116 | 116,101)", "br"), ("Só vítimas (exclui testemunhas; visão pessoas)", "vitimas"),
        ("Limpar todos os filtros", "limpar")])
    novo = dict(s.filtro)
    if acao == "limpar":
        novo = {}
    elif acao == "vitimas":
        if s.visao != "pessoas":
            raise ErroKit("O filtro de vítimas só existe na visão de pessoas.")
        novo["vitimas"] = confirmar("Analisar só vítimas (sem testemunhas)?")
    else:
        texto = ler(f"Valor para {acao} (Enter = remover este filtro): ")
        if not texto:
            novo.pop(acao, None)
        elif acao == "ano":
            try:
                novo["ano"] = _ler_anos(texto)
            except ValueError:
                raise ErroKit("Ano inválido. Exemplos: 2024 | 2023,2024 | 2020-2025.") from None
        else:
            novo[acao] = [t.strip() for t in texto.split(",") if t.strip()]
    s.base.visao(s.visao, **novo)    # valida antes de aceitar (erro mantém o filtro antigo)
    s.filtro = novo
    print(f"\n✓ Recorte: {s.recorte()}")


def opcao_contagem(s: Sessao) -> Resultado:
    tipo = escolher("Contagem:", [
        (f"Total de {s.unidade} no recorte", "total"),
        (f"Total de {s.unidade} por ano", "ano"),
        ("Casos de um indicador 0/1 (ex.: mortos, tem_curva)", "indicador")])
    df = s.dados()
    if tipo == "total":
        return frequencia.contar_total(df, s.unidade)
    if tipo == "ano":
        return frequencia.distribuicao_simples(df, "ano", s.unidade)
    nome = s.escolher_variavel("Indicadores 0/1", lambda v: v.tipo == INDICADOR)
    return frequencia.contar_indicador(df, nome, s.unidade)


def opcao_simples(s: Sessao) -> Resultado:
    nome = s.escolher_variavel("Variáveis para distribuição simples", lambda v: v.tipo != CONTINUA)
    return frequencia.distribuicao_simples(s.dados(), nome, s.unidade)


def opcao_classes(s: Sessao) -> Resultado:
    nome = s.escolher_variavel("Variáveis quantitativas", lambda v: v.quantitativa)
    k = ler("Número de classes [Enter = automático pela Aula 05]: ")
    if k and not k.isdigit():
        raise ErroKit("O número de classes deve ser um inteiro.")
    return frequencia.distribuicao_classes(s.dados(), nome, s.unidade, int(k) if k else None)


def opcao_cruzada(s: Sessao) -> Resultado:
    linha = s.escolher_variavel("1ª variável (linhas)", lambda v: True)
    coluna = s.escolher_variavel("2ª variável (colunas)", lambda v: True)
    vl, vc = variavel(linha), variavel(coluna)
    base = "linha"
    if not vl.quantitativa and not vc.quantitativa:
        base = escolher("Base da frequência relativa (Aula 06):", [
            ("Total da linha — compara a 2ª variável entre as categorias da 1ª", "linha"),
            ("Total da coluna — compara a 1ª variável entre as categorias da 2ª", "coluna"),
            ("Total geral — % de todos os casos em cada combinação", "total")], padrao=0)
    return tabulacao_cruzada(s.dados(), linha, coluna, s.unidade, base)


def opcao_central(s: Sessao) -> Resultado:
    nome = s.escolher_variavel("Variáveis (qualitativas: só moda)", lambda v: True)
    return medidas.tendencia_central(s.dados(), nome, s.unidade)


def opcao_dispersao(s: Sessao) -> Resultado:
    nome = s.escolher_variavel("Variáveis quantitativas", lambda v: v.quantitativa)
    return medidas.dispersao(s.dados(), nome, s.unidade)


def opcao_resumo(s: Sessao) -> Resultado:
    nome = s.escolher_variavel("Variáveis", lambda v: True)
    return medidas.resumo(s.dados(), nome, s.unidade)


def avisar_unidade(s: Sessao, res: Resultado):
    """Variável do acidente numa visão de pessoas/veículos: cada acidente pesa
    pelo número de pessoas/veículos. Correto se a pergunta é sobre pessoas ou
    veículos; errado se a pergunta é sobre acidentes."""

    if s.visao == "acidentes":
        return
    do_acidente = [n for n in res.variaveis
                   if VARIAVEIS[n].tabela in ("acidentes", "causas_acidente", "tipos_acidente")]
    if do_acidente:
        res.avisos.append(
            f"{', '.join(do_acidente)} é característica do acidente, aqui contada por {s.unidade} "
            f"(cada acidente pesa pelo número de {s.unidade}). Se a pergunta é sobre acidentes, "
            "use a visão acidentes.")


def depois_do_resultado(s: Sessao, res: Resultado):
    """Oferece gráfico e Excel até o usuário voltar ao menu."""

    while True:
        acoes = []
        if graficos.opcoes(res):
            acoes.append(("Gerar gráfico", "grafico"))
        acoes.append(("Salvar tabela em Excel (.xlsx)", "excel"))
        try:
            acao = escolher("E agora?", acoes)
        except Voltar:
            return
        try:
            if acao == "excel":
                print(f"\n✓ Salvo em: {salvar_excel(res, s.recorte())}")
            else:
                lista = graficos.opcoes(res)
                indice = escolher("Gráficos adequados a este resultado (Aula 06):",
                                  [(nome, i) for i, (nome, _) in enumerate(lista)], padrao=0)
                print("Gerando…")
                caminho, justificativa = graficos.gerar(res, indice, s.recorte())
                print(f"\n✓ Gráfico salvo em: {caminho}\n   · {justificativa}")
        except Voltar:
            continue
        except ErroKit as e:
            print(f"\n✗ {e}")


MENU = [
    ("Escolher visão (acidentes / pessoas / veículos)", opcao_visao),
    ("Definir filtro (ano, UF, BR, só vítimas)", opcao_filtro),
    ("Contagem", opcao_contagem),
    ("Distribuição de frequência simples", opcao_simples),
    ("Distribuição de frequência em classes", opcao_classes),
    ("Tabulação cruzada", opcao_cruzada),
    ("Medidas de tendência central (média, mediana, moda)", opcao_central),
    ("Medidas de dispersão (amplitude, desvio padrão, CV, outliers)", opcao_dispersao),
    ("Resumo completo de uma variável", opcao_resumo),
]


def cabecalho(s: Sessao):
    try:
        n = f"{fmt(len(s.dados()), 0)} {s.unidade}"
    except ErroKit as e:
        n = f"recorte inválido ({e})"
    print("\n" + "═" * 78)
    print("  Kit Analítico — Base PRF 2017–2025")
    print(f"  Visão: {s.visao} | Recorte: {s.recorte()} | {n}")
    if s.visao == "pessoas" and not s.filtro.get("vitimas"):
        print("  ⚠ Inclui testemunhas: para análise de vítimas, filtre 'só vítimas' (opção 2).")
    print("═" * 78)


def main():
    try:
        s = Sessao()
        s.dados()
    except ErroKit as e:
        print(f"✗ Não foi possível carregar a base: {e}")
        return
    while True:
        limpar_tela()
        cabecalho(s)
        for i, (texto, _) in enumerate(MENU, 1):
            print(f" {i}. {texto}")
        print(" 0. Sair")
        escolha = ler("\nEscolha uma opção: ")
        if escolha == "0":
            print("Até a próxima.")
            return
        if not (escolha.isdigit() and 1 <= int(escolha) <= len(MENU)):
            print(f"  ✗ Opção inválida. Digite um número de 0 a {len(MENU)}.")
            pausar()
            continue
        try:
            res = MENU[int(escolha) - 1][1](s)
            if isinstance(res, Resultado):
                avisar_unidade(s, res)
                limpar_tela()          # o resultado aparece sozinho na tela
                mostrar(res)
                depois_do_resultado(s, res)
        except Voltar:
            continue
        except ErroKit as e:
            print(f"\n✗ {e}")
            pausar()
        except KeyboardInterrupt:
            print("\n(interrompido; voltando ao menu)")
            pausar()
        except Exception as e:   # rede de segurança: nunca encerrar no meio do uso
            print(f"\n✗ Erro inesperado: {type(e).__name__}: {e}\n  Voltando ao menu.")
            pausar()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nAté a próxima.")
