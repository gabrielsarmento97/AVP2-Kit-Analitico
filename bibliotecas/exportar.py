"""Exportação de um Resultado para Excel (.xlsx), usada pelo menu e pelo app.

O destino pode ser um caminho de arquivo (menu) ou um buffer em memória
(io.BytesIO, para o botão de download do app).
"""

from datetime import datetime
from pathlib import Path

import pandas as pd

from .comum import Resultado

PASTA_TABELAS = Path(__file__).resolve().parents[1] / "tabelas"


def nome_arquivo(res: Resultado, extensao: str) -> str:
    return f"{datetime.now():%Y%m%d_%H%M%S}_{res.ferramenta}_{'_x_'.join(res.variaveis) or 'total'}.{extensao}"


def excel(res: Resultado, recorte: str, destino=None):
    """Grava abas Resumo, Tabela, Percentual/Por categoria, Medidas e Justificativa.

    Sem destino, salva em Kit_Analítico/tabelas/ e devolve o caminho.
    """

    if destino is None:
        PASTA_TABELAS.mkdir(exist_ok=True)
        destino = PASTA_TABELAS / nome_arquivo(res, "xlsx")
    with pd.ExcelWriter(destino) as xlsx:
        info = pd.DataFrame({"Campo": ["Análise", "Recorte", "Unidade", "n válido", "Ausentes"],
                             "Valor": [res.titulo, recorte, res.unidade, res.n_validos, res.ausentes]})
        info.to_excel(xlsx, sheet_name="Resumo", index=False)
        if res.tabela is not None:
            res.tabela.to_excel(xlsx, sheet_name="Tabela", index=False)
        for chave, aba in (("percentual", "Percentual"), ("por_categoria", "Por categoria")):
            if chave in res.extra:
                res.extra[chave].to_excel(xlsx, sheet_name=aba, index=False)
        if res.medidas:
            pd.DataFrame([(k, str(v) if not isinstance(v, (int, float)) else v)
                          for k, v in res.medidas.items()],
                         columns=["Medida", "Valor"]).to_excel(xlsx, sheet_name="Medidas", index=False)
        pd.DataFrame({"Justificativa técnica": res.justificativa + [f"Aviso: {a}" for a in res.avisos]}
                     ).to_excel(xlsx, sheet_name="Justificativa", index=False)
    return destino
