import json
import sys
from pathlib import Path
from tempfile import NamedTemporaryFile

from openpyxl import Workbook
from openpyxl.cell import WriteOnlyCell

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from conciliar import conciliar


def exportar_pendencias(lote, saida):
    destino = Path(saida)
    dados = conciliar(json.loads(Path(lote).read_text(encoding="utf-8")))
    wb = Workbook(write_only=True)
    folha = wb.create_sheet("Conferência")
    folha.append(["Linha", "Pedido", "Nota", "Recebido", "Saldo", "Motivos"])
    total = 0
    for linha in dados["linhas"]:
        if linha["resultado"] == "revisar":
            chave = WriteOnlyCell(folha, value=linha["linha"])
            chave.data_type = "s"
            folha.append([chave, linha["pedido"], linha["nota"], linha["recebimento"],
                          linha["saldo_a_receber"], ", ".join(linha["motivos"])])
            total += 1
    with NamedTemporaryFile(dir=destino.parent, suffix=".xlsx", delete=False) as tmp:
        caminho = Path(tmp.name)
    try:
        wb.save(caminho)
        caminho.replace(destino)
    finally:
        caminho.unlink(missing_ok=True)
    return total
