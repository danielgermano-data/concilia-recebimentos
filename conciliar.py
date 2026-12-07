"""Conciliação em unidades inteiras por linha de pedido."""
import argparse
import json
from collections import defaultdict
from pathlib import Path

EXEMPLO = Path(__file__).resolve().parent / "dados" / "lote.json"

def conciliar(eventos):
    if not isinstance(eventos, list):
        raise ValueError("O lote deve ser uma lista de eventos")
    vistos = {}
    totais = defaultdict(lambda: {"pedido": 0, "nota": 0, "recebimento": 0})
    duplicados = []
    for evento in eventos:
        if not isinstance(evento, dict):
            raise ValueError("Cada evento deve ser um objeto")
        tipo, chave, linha, quantidade = (evento[k] for k in ("tipo", "id", "linha", "quantidade"))
        if tipo not in ("pedido", "nota", "recebimento") or type(quantidade) is not int or quantidade <= 0:
            raise ValueError(f"Evento inválido em {chave}")
        if not all(isinstance(v, str) and v.strip() for v in (chave, linha)):
            raise ValueError("Identificador de evento e linha são obrigatórios")
        identidade = (tipo, chave)
        if identidade in vistos:
            if vistos[identidade] != evento:
                raise ValueError(f"Identificador reutilizado com conteúdo diferente: {tipo}/{chave}")
            duplicados.append({"tipo": tipo, "id": chave})
            continue
        vistos[identidade] = evento
        totais[linha][tipo] += quantidade
    resultado = []
    for linha, qtd in sorted(totais.items()):
        pendencias = []
        if not qtd["pedido"]:
            pendencias.append("pedido_ausente")
        if not qtd["nota"]:
            pendencias.append("nota_ausente")
        if qtd["nota"] != qtd["pedido"]:
            pendencias.append("faturamento_divergente")
        if qtd["recebimento"] != qtd["nota"]:
            pendencias.append("recebimento_divergente")
        resultado.append({"linha": linha, **qtd, "saldo_a_receber": qtd["nota"] - qtd["recebimento"],
                          "resultado": "revisar" if pendencias else "conciliado", "motivos": pendencias})
    return {"linhas": resultado, "repeticoes_ignoradas": duplicados}

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("arquivo", type=Path, nargs="?", default=EXEMPLO)
    args = parser.parse_args()
    try:
        print(json.dumps(conciliar(json.loads(args.arquivo.read_text(encoding="utf-8"))), ensure_ascii=False, indent=2))
    except (KeyError, ValueError, OSError) as erro:
        parser.exit(2, f"Lote rejeitado: {erro}\n")
