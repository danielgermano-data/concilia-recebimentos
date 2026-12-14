"""Verifica o executável compilado com o conciliador e um banco documental descartável."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile

root = Path(__file__).resolve().parents[1]
binario = root/"historico"/"bin"/"Release"/"net8.0"/"Historico.dll"
lote = subprocess.check_output([sys.executable, "conciliar.py"], cwd=root)
with tempfile.TemporaryDirectory() as temp:
    db = str(Path(temp)/"teste.db")
    def run(acao, nome, dados=None):
        return subprocess.run(["dotnet", str(binario), acao, db, nome], input=dados, capture_output=True)
    for _ in range(2):
        assert run("guardar","A",lote).returncode == 0
    resposta = json.loads(run("consultar","A").stdout)
    assert [(d["linha"],d["saldo"]) for d in resposta["pendencias"]] == [("P1/2",2),("P2/1",-1)]
    assert run("guardar","A",b'{"linhas":[{}]}').returncode == 2
    assert json.loads(run("consultar","A").stdout) == resposta
    assert run("guardar","B",b'{"linhas":[]}').returncode == 0
    assert json.loads(run("consultar","B").stdout)["pendencias"] == []
    assert run("consultar","C").returncode == 1
print("Persistência NoSQL confirmada: reexecução, lote isolado, rejeição sem perda e consulta inexistente.")
