"""Testes do modo demonstração: dois agentes jogam sozinhos."""

import os
import random
import tempfile
import unittest
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame

from ecras import demo as ecra_demo
from ia.viajante import Viajante
from jogo import config
from jogo.app import App
from jogo.demonstracao import Demonstracao
from jogo.partida import Historico, carregar_mapa
from ui import componentes, desenho, recursos

MAPA = carregar_mapa()


def setUpModule():
    pygame.init()
    pygame.display.set_mode((16, 16))


def tearDownModule():
    recursos.limpar()
    pygame.quit()


class TestAgentes(unittest.TestCase):
    def setUp(self):
        random.seed(11)
        self.addCleanup(random.seed)

    def test_viajante_desvia_se_da_armadilha(self):
        v = Viajante(0)
        self.assertEqual(v.decidir(MAPA, "A").destino, "C")
        self.assertEqual(v.decidir(MAPA.com_custos({"AC": 9}), "A").destino, "B")

    def test_joga_ate_ao_fim_em_todos_os_niveis(self):
        for nivel in config.NIVEIS:
            hist = Historico()
            for _ in range(5):
                d = Demonstracao(MAPA, nivel, hist)
                self.assertEqual(d.jogar(), d.partida.ganhou)
                self.assertTrue(d.partida.fim)
                self.assertLessEqual(len(d.partida.armadilhas), d.partida.regras["armadilhas"])
            self.assertEqual(len(hist.jogos), 5)
            self.assertGreater(sum(hist.escolhas.values()), 5)

    def test_sem_erros_ganha_o_nivel_1(self):
        d = Demonstracao(MAPA, 1, erro=0)
        self.assertTrue(d.jogar())
        self.assertEqual((d.partida.turnos, d.partida.erros, d.partida.pontos), (7, 0, 70))


class TestEcra(unittest.TestCase):
    def setUp(self):
        random.seed(11)
        self.addCleanup(random.seed)
        self.app = App()
        self.surf = desenho.Superficie((1280, 720), opaca=True)

    def botao(self, rotulo):
        next(b for b in self.app.ecra.botoes if b.rotulo == rotulo).activar()

    def ate(self, fase):
        for _ in range(2000):
            if self.app.ecra.fase == fase:
                return
            self.app.actualizar(0.05)
        self.fail(f"não chegou à fase «{fase}»")

    def test_joga_sozinho_e_os_textos_cabem_no_painel(self):
        self.app.escolher_nivel()
        self.botao("Demonstração")
        ecra = self.app.ecra
        espaco = ecra_demo.FUNDO - ecra_demo.TOPO
        for nivel in config.NIVEIS:
            for _ in range(6):
                ecra._nova_viagem(nivel)
                while ecra.fase != "fim":
                    fase = ecra.fase
                    while ecra.fase == fase:
                        self.app.actualizar(0.5)
                    alturas = [ecra.altura_bloco(b[2]) + 8 for b in ecra.blocos()]
                    self.assertLessEqual(sum(alturas) - 8, espaco, ecra.blocos())
            self.app.desenhar(self.surf)
        self.assertEqual(sum(ecra.vitorias), 18)
        self.botao("Outra viagem")
        self.assertEqual(ecra.fase, "pensar")

    def test_abre_no_nivel_escolhido_e_volta_a_escolha(self):
        self.app.ir("inicio")
        self.assertNotIn("Demonstração", [b.rotulo for b in self.app.ecra.botoes])
        self.app.historico[0] = Historico()
        self.app.historico[0].nivel_max = 2
        self.app.escolher_nivel()
        self.botao("Demonstração")
        self.assertEqual(self.app.ecra.demo.partida.nivel, 2)
        self.botao("Sair")
        self.assertEqual(type(self.app.ecra).__name__, "Nivel")

    def test_pausa_passo_e_velocidade(self):
        self.app.ir("demo")
        ecra = self.app.ecra
        self.botao("Pausar")
        for _ in range(200):
            self.app.actualizar(0.05)
        self.assertEqual((ecra.fase, ecra.demo.partida.pos), ("pensar", "A"))
        self.botao("Passo")
        self.assertEqual(ecra.fase, "viajar")
        self.botao("Passo")                 # a meio da viagem não faz nada
        self.ate("resposta")
        for _ in range(200):
            self.app.actualizar(0.05)
        self.assertEqual(ecra.fase, "resposta")
        self.botao("Velocidade ×1")
        self.assertEqual(ecra.velocidade, 2)
        self.botao("Continuar")
        self.ate("fim")

    def test_nao_mexe_na_viagem_nem_na_gravacao(self):
        with tempfile.TemporaryDirectory() as pasta:
            f = Path(pasta) / "g.json"
            app = self.app = App(f)
            app.novo_jogo(2)
            app.partida.avancar("C")
            app.ir("mapa")
            app.gravar()
            antes, visto = f.read_bytes(), app.kand_visto
            app.ir("demo")
            app.desenhar(self.surf)
            componentes.definir_rato((0, 0))
            self.ate("fim")
            app.gravar()
            self.assertEqual(f.read_bytes(), antes)
            self.assertEqual(app.kand_visto, visto)
            app.ir("inicio")
            app.retomar()
            self.assertEqual(app.ecra.partida.pos, "C")


if __name__ == "__main__":
    unittest.main()
