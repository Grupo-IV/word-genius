"""Testes dos resultados do relatório: valores certos e repetíveis."""

import unittest

from ferramentas import medir_resultados as medir
from jogo.partida import carregar_mapa


class TestResultados(unittest.TestCase):
    def test_pesquisa(self):
        self.assertEqual(medir.tabela_pesquisa(carregar_mapa()),
                         [("Largura", 9, 11), ("Custo uniforme", 7, 11), ("A*", 7, 10)])

    def test_cortes(self):
        self.assertEqual(medir.tabela_cortes(carregar_mapa()), [(1, 1039, 260), (2, 6191, 1098)])

    def test_a_mesma_semente_da_o_mesmo_resultado(self):
        caso = (2, 0.3, 30, 1)
        self.assertEqual(medir.taxa_vitorias(caso), medir.taxa_vitorias(caso))
        self.assertEqual(medir.taxa_vitorias((1, 0, 5, 1)), 1)


if __name__ == "__main__":
    unittest.main()
