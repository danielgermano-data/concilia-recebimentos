import unittest
from conciliar import conciliar

class FormatoLote(unittest.TestCase):
    def test_rejeita_estruturas_invalidas(self):
        for lote in ({}, [None], [{"tipo": [], "id": "1", "linha": "1", "quantidade": 1}]):
            with self.subTest(lote=lote), self.assertRaises(ValueError):
                conciliar(lote)
