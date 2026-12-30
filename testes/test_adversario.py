"""Testes do Kandengue: planear, decidir (Minimax/Expectimax) e aprender."""

import json
import random
import unittest
from unittest import mock

from ia import adversario, aprendizagem, astar
from ia.rival import Kandengue
from jogo import config
from jogo.partida import Historico, Partida, carregar_mapa

MAPA = carregar_mapa()


def forca_bruta(mapa, pos, restam, custo, postas=frozenset(), modelo=None):
    """Valor exacto do jogo, sem cortes: serve para conferir o alfa-beta."""
    if pos == mapa.chegada:
        return 0

    def mover(usadas, r):
        vals = {b: c + (custo if (pos, b) in usadas else 0)
                + forca_bruta(mapa, b, r, custo, usadas, modelo)
                for b, c in mapa.vizinhos(pos).items()}
        if modelo is None:
            return min(vals.values())
        return sum(modelo(pos)[b] * v for b, v in vals.items())
    valores = [mover(postas, restam)]
    if restam:
        valores += [mover(postas | {lig}, restam - 1)
                    for lig in adversario.ligacoes_possiveis(mapa, pos, postas)]
    return max(valores)


class TestDecidir(unittest.TestCase):
    def test_minimax_igual_a_forca_bruta(self):
        sorte = random.Random(4)
        cortes = 0
        for _ in range(12):
            extras = {a + b: sorte.randint(0, 3) for a in MAPA.ligacoes for b in MAPA.vizinhos(a)}
            mapa = MAPA.com_custos(extras)
            pos, restam = sorte.choice("ABCEG"), sorte.choice((1, 1, 2))
            d = adversario.decidir(mapa, pos, restam, 2)
            self.assertEqual(d.valor, forca_bruta(mapa, pos, restam, 2))
            self.assertEqual(d.base, astar.procurar(mapa, pos)[1])
            cortes += d.cortes
        self.assertGreater(cortes, 0)

    def test_expectimax_igual_a_forca_bruta(self):
        escolhas = {"AC": 5, "CE": 4, "EH": 3}

        def modelo(no):
            return aprendizagem.probabilidades_escolha(escolhas, MAPA, no)
        for pos in "CEG":
            self.assertAlmostEqual(adversario.decidir(MAPA, pos, 1, 2, modelo=modelo).valor,
                                   forca_bruta(MAPA, pos, 1, 2, modelo=modelo))

    def test_ha_sempre_desvio(self):
        for pos in MAPA.paragens:
            for a, _ in adversario.ligacoes_possiveis(MAPA, pos):
                self.assertGreater(len(MAPA.vizinhos(a)), 1)

    def test_o_que_aprende_muda_a_armadilha(self):
        """Em Camabatela, põe a armadilha no caminho que o jogador costuma escolher."""
        for habito in ("GI", "GJ"):
            d = adversario.decidir(MAPA, "G", 1, 2, modelo=lambda no: (
                aprendizagem.probabilidades_escolha({habito: 9}, MAPA, no)))
            self.assertEqual("".join(d.ligacao), habito)


class TestRival(unittest.TestCase):
    def test_replaneia_quando_as_estradas_mudam(self):
        k = Kandengue("A")
        k.agir(MAPA)
        k.agir(MAPA)
        self.assertEqual((k.pos, k.plano(MAPA)[0]), ("C", ["C", "E", "G", "J", "K"]))
        chuva = MAPA.com_custos({"CE": 9})
        k.agir(chuva)
        self.assertEqual(k.pos, "F")

    def test_faz_o_caminho_optimo(self):
        k, turnos = Kandengue("A"), 0
        while True:
            turnos += 1
            if k.agir(MAPA):
                break
        self.assertEqual(turnos, 7)
        self.assertEqual(k.turnos_andados(), 7)

    def test_peso_muda_o_kandengue_mas_nao_o_melhor_caminho(self):
        with mock.patch.object(config, "PESO_HEURISTICA", 2):
            p = Partida(MAPA)
            self.assertEqual(p.falta_kandengue(), 8)
            self.assertEqual(p.custo_melhor, 7)
            self.assertEqual(Partida.de_dict(MAPA, p.para_dict()).falta_kandengue(), 8)
        self.assertEqual(Partida(MAPA).falta_kandengue(), 7)

    def test_armadilha_so_custa_ao_jogador(self):
        p = Partida(MAPA)
        p.armadilhas = ["AC"]
        self.assertEqual(p.mapa_rival().custo("A", "C"), 2)
        self.assertEqual(p.avancar("C"), 2 + config.ARMADILHA_CUSTA)
        self.assertEqual(p.custo_caminho(), 4)


class TestAprender(unittest.TestCase):
    def test_probabilidades(self):
        p = aprendizagem.probabilidades_escolha({}, MAPA, "A")
        self.assertEqual(p, {"B": 0.5, "C": 0.5})
        p = aprendizagem.probabilidades_escolha({"AC": 2}, MAPA, "A")
        self.assertEqual(p, {"B": 0.25, "C": 0.75})

    def test_ajuda_quem_erra_muito(self):
        h = Historico()
        self.assertEqual(aprendizagem.ajuste_avanco(h), 0)
        for _ in range(6):
            h.registar_erro("mutu")
        self.assertEqual(aprendizagem.ajuste_avanco(h), 1)
        for _ in range(20):
            h.registar_acerto("mutu")
        self.assertEqual(aprendizagem.ajuste_avanco(h), 0)


class TestNiveis(unittest.TestCase):
    def jogar(self, nivel, erro, sorte):
        """Joga pelo melhor caminho de cada momento; ``erro`` = probabilidade de errar."""
        p = Partida(MAPA, nivel=nivel)
        while not p.chegou():
            p.avancar(astar.procurar(p.mapa_jogador(), p.pos)[0][1])
            falhou = sorte.random() < erro
            if falhou:
                p.errar(["x"])
            p.acertar(["x"], int(falhou), 0)
            p.contar_embalo(int(falhou))
            self.assertLessEqual(len(p.armadilhas), p.regras["armadilhas"])
        p.terminar()
        return p.ganhou

    def test_dificuldade_cresce_mas_ganha_se(self):
        random.seed(7)
        self.addCleanup(random.seed)
        sorte = random.Random(7)
        taxa = {(n, e): sum(self.jogar(n, e, sorte) for _ in range(150)) / 150
                for n in config.NIVEIS for e in (0, 0.4)}
        self.assertEqual(taxa[1, 0], 1)
        self.assertGreater(taxa[2, 0], 0.9)
        self.assertGreater(taxa[3, 0], 0.75)
        self.assertGreater(taxa[1, 0.4], taxa[2, 0.4])
        self.assertGreater(taxa[2, 0], taxa[3, 0])

    def test_ganhar_abre_o_seguinte(self):
        h = Historico()
        self.assertTrue(h.registar_vitoria(1))
        self.assertFalse(h.registar_vitoria(1))
        self.assertTrue(h.registar_vitoria(2))
        self.assertFalse(h.registar_vitoria(3))
        self.assertEqual(Historico.de_dict(h.para_dict()).nivel_max, 3)

    def test_embalo(self):
        p = Partida(MAPA, nivel=3)
        self.assertFalse(p.contar_embalo(0))
        self.assertTrue(p.contar_embalo(0))
        self.assertEqual(p.parado, 1)
        p.contar_embalo(0)
        self.assertFalse(p.contar_embalo(1))   # errar à primeira recomeça a conta
        self.assertEqual(p.embalo, 0)


class TestGravar(unittest.TestCase):
    def test_ida_e_volta(self):
        p = Partida(MAPA, nivel=3)
        for no in "CEG":
            p.avancar(no)
        d = json.loads(json.dumps(p.para_dict()))
        self.assertEqual(Partida.de_dict(MAPA, d).para_dict(), p.para_dict())

    def test_partida_gravada_antes_dos_niveis(self):
        p = Partida(MAPA)
        for no in "CEG":
            p.avancar(no)
        d = {k: v for k, v in p.para_dict().items()
             if k in ("jogador", "avanco", "pos", "caminho", "turnos", "pontos", "perdidos",
                      "seguidas", "erros", "certas", "rival_primeiro", "fim", "ganhou",
                      "aprendidas", "rever", "usadas", "desafio")}
        q = Partida.de_dict(MAPA, d)
        self.assertEqual((q.nivel, q.rival.pos, q.custos), (1, p.rival.pos, p.custos))


if __name__ == "__main__":
    unittest.main()
