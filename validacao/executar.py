"""Extrai e concilia as quantidades do processo 177/2024 do CRCMG."""

import hashlib
import io
import json
from pathlib import Path
import re
import sys
from urllib.request import Request, urlopen

from pypdf import PdfReader

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from conciliar import conciliar

URL = "https://crcmg.org.br/wp-content/uploads/2024/11/PROCESSO-COMPLETO-8.pdf"
raw = (
    Path(sys.argv[1]).read_bytes()
    if len(sys.argv) > 1
    else urlopen(Request(URL, headers={"User-Agent": "Portfolio-Daniel/1.0"}), timeout=60).read()
)
digest = hashlib.sha256(raw).hexdigest()
assert digest == "099e5ecac93f3fc1e89f71f6465d27aa3c3f124a264cfbfecf75b688fdea51f7"
doc = PdfReader(io.BytesIO(raw))


def pagina(n):
    return " ".join(doc.pages[n - 1].extract_text(extraction_mode="layout").split())


def unidades_em_caixas(txt):
    m = re.search(r"(\d+) \(duas\) caixas, com (\d+) unidades de caneta", txt, re.I)
    if not m:
        raise ValueError("Quantidade ou fator de conversão ausente")
    return int(m[1]) * int(m[2])


pedido, atesto, nf = map(pagina, (15, 16, 17))
assert "12462" in pedido and "12462" in atesto and "foram recebidos" in atesto
item = re.search(r"CANETA BIC CRISTAL AZUL.+?\bUN\s+(\d+),0000\s+1,2000\s+120,00", nf)
assert item, "Item da nota não reconhecido"
eventos = [
    dict(tipo=t, id=f"crcmg-177-p{n}", linha="12462-caneta-azul", quantidade=q)
    for t, n, q in [
        ("pedido", 15, unidades_em_caixas(pedido)),
        ("nota", 17, int(item[1])),
        ("recebimento", 16, unidades_em_caixas(atesto)),
    ]
]
res = conciliar(eventos + [eventos[-1]])
assert (
    res["linhas"][0]["resultado"] == "conciliado"
    and res["linhas"][0]["recebimento"] == 100
)
assert (
    len(res["repeticoes_ignoradas"]) == 1 and res["linhas"][0]["saldo_a_receber"] == 0
)
print(
    json.dumps(
        dict(
            fonte=URL,
            sha256=digest,
            unidade="caneta",
            eventos=eventos,
            controle="reenvio local do atesto",
            resultado=res,
        ),
        ensure_ascii=False,
        indent=2,
    )
)
