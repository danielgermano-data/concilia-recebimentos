"""Executa a tarefa Robot real e relê os valores do arquivo Excel."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from openpyxl import load_workbook

root = Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as temp:
    pasta = Path(temp)
    arquivo = pasta / "pendencias.xlsx"
    lote = pasta / "lote.json"
    cmd = [sys.executable, "-m", "robot", "-d", str(pasta), "--variable", "LOTE:"+str(lote),
           "--variable", "SAIDA:"+str(arquivo), str(root/"automacao"/"conferencia.robot")]
    original = json.loads((root/"dados"/"lote.json").read_text(encoding="utf-8"))
    for _ in range(2):
        lote.write_text(json.dumps(original), encoding="utf-8")
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL)
        with arquivo.open("rb") as stream:
            wb = load_workbook(stream, read_only=True)
            rows = list(wb.active.values)
            wb.close()
        assert [(r[0],r[4]) for r in rows[1:]] == [("P1/2",2),("P2/1",-1)]
    antes = arquivo.read_bytes()
    lote.write_text("{}", encoding="utf-8")
    assert subprocess.run(cmd, stdout=subprocess.DEVNULL).returncode != 0
    assert arquivo.read_bytes() == antes
    for eventos, total in (([],0),([{"id":"X","tipo":"recebimento","linha":"=1+1","quantidade":1}],1)):
        lote.write_text(json.dumps(eventos), encoding="utf-8")
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL)
        wb = load_workbook(arquivo)
        assert wb.active.max_row == total+1
        if total:
            assert wb.active["A2"].data_type == "s"
        wb.close()
print("Robot/Excel: conteúdo, reexecução, lote vazio, identificador textual e preservação após erro verificados.")
