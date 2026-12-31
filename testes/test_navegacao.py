"""Testes de navegação: troca de ecrãs, modais e um jogo do início ao fim.

Usa o controlador SDL «dummy» para construir os ecrãs sem abrir a janela.
"""

import os
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame

from jogo.app import App
from ui import componentes, desenho, recursos


def setUpModule():
    pygame.init()
    pygame.display.set_mode((16, 16))


def tearDownModule():
    recursos.limpar()  # as letras guardadas não sobrevivem ao pygame.quit()
    pygame.quit()


def _ecra(app):
    return type(app.ecra).__name__


def _modal(app):
    return type(app.modal).__name__ if app.modal else None


class TestNavegacao(unittest.TestCase):
    def setUp(self):
        self.app = App()

    def test_comeca_no_inicio_sem_partida(self):
        self.assertEqual(_ecra(self.app), "Inicio")
        self.assertIsNone(self.app.partida)
        self.assertIsNone(self.app.modal)

    def test_ir_para_os_ecras_sem_partida(self):
        for nome, classe in [("dicionario", "Dicionario"),
                             ("progresso", "Progresso"),
                             ("como", "Como"),
                             ("quem", "Quem")]:
            self.app.ir(nome)
            self.assertEqual(_ecra(self.app), classe)

    def test_pausa_abre_e_fecha(self):
        self.app.abrir_pausa()
        self.assertEqual(_modal(self.app), "Pausa")
        self.app.fechar_modal()
        self.assertIsNone(self.app.modal)

    def test_novo_jogo_abre_o_mapa(self):
        self.app.novo_jogo()
        self.assertIsNotNone(self.app.partida)
        self.assertEqual(_ecra(self.app), "Mapa")
        self.assertEqual(self.app.partida.pos, "A")

    def test_entrar_paragem_e_comecar_desafio(self):
        self.app.novo_jogo()
        self.app.entrar_paragem("C")
        self.assertEqual(_modal(self.app), "Entrada")
        self.assertEqual(self.app.alvo, "C")
        self.app.comecar_desafio()
        self.assertEqual(_ecra(self.app), "Desafio")
        self.assertEqual(_modal(self.app), "Licao")  # palavra nova: o Kota ensina
        self.app.fechar_modal()
        self.assertIsNone(self.app.modal)
        self.assertTrue(self.app.desafio_ativo)
        self.assertEqual(self.app.partida.pos, "C")

    def test_resposta_certa_e_continuar(self):
        self.app.novo_jogo()
        self.app.entrar_paragem("C")
        self.app.comecar_desafio()
        self.app.responder_certo("C", 0, 0)
        self.assertEqual(_modal(self.app), "RespostaCerta")
        self.assertEqual(self.app.partida.pontos, 10)
        self.app.continuar_viagem()
        self.assertEqual(_ecra(self.app), "Mapa")
        self.assertIsNone(self.app.modal)
        self.assertFalse(self.app.desafio_ativo)

    def test_resposta_errada(self):
        self.app.novo_jogo()
        self.app.entrar_paragem("C")
        self.app.comecar_desafio()
        self.app.responder_errado("C", ["muxima"], "Quase!")
        self.assertEqual(_modal(self.app), "RespostaErrada")
        self.assertEqual(self.app.partida.erros, 1)

    def test_raciocinio_do_kota_volta_a_resposta(self):
        self.app.novo_jogo()
        self.app.partida.pos = "F"
        self.app.entrar_paragem("H")  # paragem do desafio do plural
        self.app.comecar_desafio()
        surf = desenho.Superficie((1280, 720), opaca=True)
        for responder, janela in (
                (lambda: self.app.responder_errado("H", ["mutu"], "Quase!"), "RespostaErrada"),
                (lambda: self.app.responder_certo("H", 1, 0), "RespostaCerta")):
            responder()
            next(b for b in self.app.modal.botoes if b.rotulo == "Como pensa o Kota").activar()
            self.assertEqual(_modal(self.app), "PensarKota")
            self.assertEqual(len(self.app.modal.partes), 5)  # factos, 3 regras, conclusão
            self.app.desenhar(surf)
            self.app.escape()
            self.assertEqual(_modal(self.app), janela)
        self.app.continuar_viagem()
        self.assertIsNone(self.app.modal)

    def test_so_o_plural_mostra_o_raciocinio(self):
        self.app.novo_jogo()
        self.app.entrar_paragem("C")
        self.app.comecar_desafio()
        self.app.responder_certo("C", 0, 0)
        self.assertEqual([b.rotulo for b in self.app.modal.botoes], ["Continuar viagem"])

    def test_retomar_volta_ao_desafio_em_curso(self):
        self.app.novo_jogo()
        self.app.entrar_paragem("C")
        self.app.comecar_desafio()
        self.app.ir("dicionario")
        self.assertEqual(_ecra(self.app), "Dicionario")
        self.app.retomar()
        self.assertEqual(_ecra(self.app), "Desafio")

    def test_jogo_completo_chega_ao_fim_com_vitoria(self):
        self.app.novo_jogo()
        for destino in ["C", "E", "G", "J", "K"]:
            self.app.entrar_paragem(destino)
            self.app.comecar_desafio()
            self.app.responder_certo(destino, 0, 0)
            self.app.continuar_viagem()
        self.assertEqual(_ecra(self.app), "Fim")
        self.assertTrue(self.app.partida.fim)
        self.assertTrue(self.app.partida.ganhou)
        self.assertEqual(self.app.partida.pontos, 70)

    def test_barra_desenha_com_o_rato_por_cima(self):
        # Regressão: as pastilhas da barra têm fundo transparente; passar o
        # rato por cima não pode rebentar (escurecer de None).
        self.app.novo_jogo()
        surf = desenho.Superficie((1280, 720), opaca=True)
        for alvo in [(60, 30), (564, 50), (661, 50), (778, 50), (1228, 50)]:
            componentes.definir_rato(alvo)
            self.app.desenhar(surf)  # antes rebentava com TypeError
        componentes.definir_rato((0, 0))

    def test_janela_ia_diz_com_quantas_escolhas_aprendeu(self):
        self.app.novo_jogo(3)
        self.app.partida.escolhas.update({"AB": 1, "AC": 3, "CE": 2})
        self.app.abrir_modal("pensar")
        texto = self.app.modal.partes[2][2]
        self.assertIn("Porto Amboim (67%)", texto)
        self.assertIn("Aprendeu com 6 escolhas tuas, 4 nesta paragem.", texto)

    def test_ver_resultado_depois_do_fim(self):
        self.app.novo_jogo()
        for destino in ["C", "E", "G", "J", "K"]:
            self.app.entrar_paragem(destino)
            self.app.comecar_desafio()
            self.app.responder_certo(destino, 0, 0)
            self.app.continuar_viagem()
        self.app.ir("resultado")
        self.assertEqual(_ecra(self.app), "Resultado")


if __name__ == "__main__":
    unittest.main()
