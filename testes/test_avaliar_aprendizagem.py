"""Testes do treino e da avaliação do modelo de escolhas."""

import random
import unittest

from ferramentas import avaliar_aprendizagem as avaliar
from jogo.partida import carregar_mapa

MAPA = carregar_mapa()


class TestAvaliar(unittest.TestCase):
    def test_treinar_conta_as_escolhas(self):
        self.assertEqual(avaliar.treinar([[("A", "C"), ("C", "E")], [("A", "C")]]),
                         {"AC": 2, "CE": 1})

    def test_treino_melhora_a_previsao_em_viagens_novas(self):
        sorte = random.Random(5)
        antes = depois = 0
        for _ in range(20):
            jogador = avaliar.Jogador(MAPA, sorte)
            treino = [jogador.viagem() for _ in range(30)]
            teste = [jogador.viagem() for _ in range(30)]
            acerto, perda = avaliar.avaliar({}, MAPA, teste)
            self.assertAlmostEqual(acerto, 0.5)
            antes += perda
            depois += avaliar.avaliar(avaliar.treinar(treino), MAPA, teste)[1]
        self.assertLess(depois, 0.85 * antes)

    def test_a_mesma_semente_da_o_mesmo_resultado(self):
        self.assertEqual(avaliar.medir_jogador("1/0"), avaliar.medir_jogador("1/0"))


if __name__ == "__main__":
    unittest.main()
