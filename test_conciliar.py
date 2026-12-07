import json
import unittest
from conciliar import EXEMPLO, conciliar

class Conciliacao(unittest.TestCase):
    def setUp(self):
        self.eventos = json.loads(EXEMPLO.read_text())

    def test_reentrega_e_divergencias(self):
        r = conciliar(self.eventos)
        a, b, c = r["linhas"]
        self.assertEqual((a["recebimento"], a["resultado"]), (100, "conciliado"))
        self.assertEqual(b["saldo_a_receber"], 2)
        self.assertIn("pedido_ausente", c["motivos"])
        self.assertEqual(len(r["repeticoes_ignoradas"]), 1)

    def test_conflito_rejeita_lote(self):
        with self.assertRaisesRegex(ValueError, "reutilizado"):
            conciliar(self.eventos + [dict(self.eventos[0], quantidade=1)])

    def test_ordem_e_reprocessamento(self):
        self.assertEqual(conciliar(self.eventos)["linhas"], conciliar(self.eventos[::-1] * 2)["linhas"])

    def test_quantidade_invalida(self):
        for v in (0, -1, True, 0.5):
            with self.assertRaises(ValueError):
                conciliar([dict(self.eventos[0], quantidade=v)])
