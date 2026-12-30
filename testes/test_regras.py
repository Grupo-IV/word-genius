"""Testes das regras: custos, turnos, pontos, pistas e vitória/derrota."""

import unittest

from ia import astar
from jogo import config, desafios
from jogo.partida import Historico, Partida, carregar_mapa


class TestMapa(unittest.TestCase):
    def setUp(self):
        self.mapa = carregar_mapa()

    def test_custos_das_ligacoes(self):
        self.assertEqual(self.mapa.custo("A", "B"), 1)
        self.assertEqual(self.mapa.custo("A", "C"), 2)
        self.assertEqual(self.mapa.custo("G", "J"), 1)
        self.assertEqual(self.mapa.custo("J", "K"), 2)
        self.assertIsNone(self.mapa.custo("A", "K"))

    def test_melhor_caminho_custa_7(self):
        caminho = astar.melhor_caminho(self.mapa)
        self.assertEqual(caminho, ["A", "C", "E", "G", "J", "K"])
        custo = sum(self.mapa.custo(caminho[i], caminho[i + 1])
                    for i in range(len(caminho) - 1))
        self.assertEqual(custo, 7)


class TestTurnos(unittest.TestCase):
    def setUp(self):
        self.p = Partida(carregar_mapa())

    def test_avancar_gasta_o_custo(self):
        self.p.avancar("C")
        self.assertEqual(self.p.turnos, 2)
        self.assertEqual(self.p.pos, "C")

    def test_erro_custa_1_turno(self):
        self.p.errar(["muxima"])
        self.assertEqual(self.p.turnos, 1)
        self.assertEqual(self.p.erros, 1)

    def test_dois_erros_seguidos_rival_perde_turno(self):
        self.assertFalse(self.p.errar(["muxima"]))
        self.assertTrue(self.p.errar(["muxima"]))
        self.assertEqual(self.p.perdidos, 1)
        # a contagem recomeça depois disso
        self.assertEqual(self.p.seguidas, 0)

    def test_acerto_reinicia_erros_seguidos(self):
        self.p.errar(["muxima"])
        self.p.acertar(["muxima"], 0, 0)
        self.assertEqual(self.p.seguidas, 0)
        self.assertFalse(self.p.errar(["muxima"]))  # não dispara o rival


class TestPontos(unittest.TestCase):
    def setUp(self):
        self.p = Partida(carregar_mapa())

    def test_certo_a_primeira_segunda_e_depois(self):
        self.assertEqual(self.p.acertar(["a"], 0, 0), config.PONTOS_PRIMEIRA)
        self.assertEqual(self.p.acertar(["b"], 1, 0), config.PONTOS_SEGUNDA)
        self.assertEqual(self.p.acertar(["c"], 2, 0), config.PONTOS_DEPOIS)

    def test_pista_desconta_2(self):
        self.assertEqual(self.p.acertar(["a"], 0, 1), 8)
        self.assertEqual(self.p.acertar(["b"], 0, 2), 6)

    def test_pista_nunca_abaixo_de_zero(self):
        self.assertEqual(self.p.acertar(["a"], 2, 10), 0)


class TestVitoriaDerrota(unittest.TestCase):
    def setUp(self):
        self.mapa = carregar_mapa()

    def test_empate_ganha_o_jogador(self):
        p = Partida(self.mapa)
        p.turnos = 7  # exactamente o melhor caminho
        p.pos = "K"
        self.assertTrue(p.terminar())
        self.assertTrue(p.ganhou)
        self.assertEqual(p.pontos, config.BONUS_CHEGADA)

    def test_kandengue_primeiro_quando_passa_de_7(self):
        p = Partida(self.mapa, avanco=0)
        p.gastar(7)
        self.assertFalse(p.rival_primeiro)
        p.gastar(1)
        self.assertTrue(p.rival_primeiro)

    def test_avanco_atrasa_a_partida_do_kandengue(self):
        p = Partida(self.mapa, avanco=2)
        p.gastar(2)
        self.assertEqual(p.progresso_kandengue(), 0)
        p.gastar(7)
        self.assertFalse(p.rival_primeiro)
        p.gastar(1)
        self.assertTrue(p.rival_primeiro)

    def test_partida_completa_sem_erros_ganha_com_70(self):
        p = Partida(self.mapa)
        for destino in ["C", "E", "G", "J", "K"]:
            p.avancar(destino)
            p.acertar(desafios.palavras_do_desafio(desafios.spec(destino)), 0, 0)
        self.assertEqual(p.turnos, 7)
        self.assertTrue(p.terminar())
        self.assertTrue(p.ganhou)
        self.assertEqual(p.pontos, 70)
        self.assertEqual(len(p.aprendidas_finais()), 5)

    def test_muitos_erros_perde(self):
        p = Partida(self.mapa)
        for destino in ["B", "E", "H", "J", "K"]:
            p.avancar(destino)
            p.errar(["x"])
            p.errar(["x"])
            p.acertar(["x"], 2, 0)
        self.assertTrue(p.rival_primeiro)
        p.terminar()
        self.assertFalse(p.ganhou)


class TestDesafios(unittest.TestCase):
    def test_tipo_por_paragem(self):
        self.assertEqual(desafios.tipo("B"), "cartoes")
        self.assertEqual(desafios.tipo("D"), "forma")
        self.assertEqual(desafios.tipo("G"), "cruzadas")
        self.assertEqual(desafios.tipo("H"), "plural")

    def test_resposta_certa_dos_cartoes(self):
        self.assertEqual(desafios.spec("B")["certa"], "coração")
        self.assertEqual(desafios.spec("K")["certa"], "coisa")

    def test_mensagem_de_erro_do_plural_mostra_resposta(self):
        msg = desafios.mensagem_erro(desafios.spec("H"))
        self.assertIn("atu", msg)

    def test_palavras_descobertas_nas_cruzadas(self):
        self.assertEqual(set(desafios.palavras_do_desafio(desafios.spec("G"))),
                         {"muxima", "menya", "kima", "kamba"})


class TestHistorico(unittest.TestCase):
    def test_dominadas_e_dificeis(self):
        h = Historico()
        h.registar_acerto("muxima")
        h.registar_erro("mutu")
        h.registar_erro("mutu")
        self.assertIn("muxima", h.dominadas())
        self.assertIn("mutu", h.dificeis())
        self.assertTrue(h.descoberta("muxima"))
        self.assertFalse(h.descoberta("kima"))


if __name__ == "__main__":
    unittest.main()
