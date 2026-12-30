"""Joga como uma pessoa: cliques e teclas verdadeiros, com um fotograma entre
premir e largar o botão, e gravação em ficheiro."""

import json
import os
import tempfile
import unittest
from pathlib import Path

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


class Jogador:
    """Conduz a App com eventos, como o ``main``."""

    def __init__(self, ficheiro=None, abertura=False):
        self.app = App(ficheiro, abertura=abertura)
        self.surf = desenho.Superficie((1280, 720), opaca=True)

    def quadro(self, dt=0.05):
        self.app.actualizar(dt)
        self.app.desenhar(self.surf)

    def esperar(self, segundos):
        for _ in range(int(segundos / 0.05)):
            self.app.actualizar(0.05)
        self.quadro()

    def clicar(self, pos):
        pos = (round(pos[0]), round(pos[1]))
        componentes.definir_rato(pos)
        for tipo in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP):
            self.app.tratar_evento(pygame.event.Event(tipo, button=1, pos=pos), pos)
            self.quadro()

    def botao(self, rotulo):
        dono = self.app.modal or self.app.ecra
        b = next(b for b in dono.botoes if b.rotulo == rotulo)
        self.clicar(b.rect.center)

    def tecla(self, key, unicode=""):
        self.app.tratar_evento(
            pygame.event.Event(pygame.KEYDOWN, key=key, unicode=unicode, mod=0), (0, 0))
        self.quadro()

    def viajar(self, no):
        self.esperar(2.5)  # a câmara chega à vista da viagem
        self.clicar(self.app.ecra._tela(no))
        self.botao("Começar desafio")
        self.esperar(1.5)
        if self.app.modal:
            self.botao("Já sei, vamos ao desafio")

    def resolver(self):
        e = self.app.ecra
        if e.tipo in ("cartoes", "plural"):
            i = e.ordem.index(e.spec["certa"])
            self.clicar(e.op_rects[i].center)
        elif e.tipo == "forma":
            for letra in e.spec["alvo"]:
                self.tecla(0, letra.lower())
            self.botao("Confirmar")
        else:
            for k, info in e.grelha["celulas"].items():
                self.clicar(e._cel_rect(*map(int, k.split(","))).center)
                self.tecla(0, info["sol"].lower())
            self.botao("Confirmar")

    def nome(self):
        return type(self.app.modal or self.app.ecra).__name__


class TestJogar(unittest.TestCase):
    def test_da_abertura_a_vitoria(self):
        j = Jogador(abertura=True)
        self.assertEqual(j.nome(), "Abertura")
        j.esperar(3.5)
        self.assertEqual(j.app.ecra.fase, "titulo")
        j.clicar((640, 600))                      # ainda a carregar: não avança
        self.assertEqual(j.nome(), "Abertura")
        j.esperar(4)
        j.clicar((640, 600))
        self.assertEqual(j.nome(), "Inicio")
        j.botao("Novo jogo")
        j.botao("Continuar")
        self.assertEqual(j.nome(), "Nivel")
        j.clicar(j.app.ecra.botoes[1].rect.center)  # fechado: não se escolhe
        self.assertEqual(j.app.nivel, 1)
        j.botao("Começar")
        self.assertEqual(j.nome(), "Como")        # primeira vez: explica as regras
        j.botao("Entendi")
        for no in "CEGJK":
            self.assertEqual(j.nome(), "Mapa")
            j.viajar(no)
            self.assertEqual(j.nome(), "Desafio")
            j.resolver()
            self.assertEqual(j.nome(), "RespostaCerta")
            j.botao("Continuar viagem")
        self.assertEqual(j.nome(), "Fim")
        self.assertTrue(j.app.partida.ganhou)
        self.assertEqual(j.app.partida.pontos, 70)
        j.botao("Ver resultado")
        self.assertEqual(j.nome(), "Resultado")
        self.assertEqual(j.app.hist().escolhas, {"AC": 1, "CE": 1, "EG": 1, "GJ": 1, "JK": 1})
        j.botao("Ir ao nível 2")                  # ganhar abriu o nível seguinte
        self.assertEqual((j.nome(), j.app.partida.nivel), ("Mapa", 2))

    def test_nivel_2_ate_ao_fim(self):
        self._jogar_nivel(2)

    def test_nivel_3_ate_ao_fim(self):
        self._jogar_nivel(3)

    def _jogar_nivel(self, nivel):
        j = Jogador()
        j.app.novo_jogo(nivel)
        while j.nome() == "Mapa":
            j.botao("IA")
            self.assertEqual(j.nome(), "Pensar")
            j.botao("Entendi")
            j.viajar(sorted(j.app.ecra._abertos())[0])
            j.quadro()
            pista = j.app.ecra.btn_pista
            self.assertEqual(pista.inativo, nivel == 3 or j.app.ecra._sem_mais_pistas())
            j.resolver()
            self.assertEqual(j.nome(), "RespostaCerta")
            j.botao("Continuar viagem")
        self.assertEqual(j.nome(), "Fim")
        j.botao("Ver resultado")

    def test_errar_muito_da_derrota(self):
        j = Jogador()
        j.app.novo_jogo()
        for no in "BEHJK":
            j.viajar(no)
            e = j.app.ecra
            if e.tipo in ("cartoes", "plural"):
                errada = next(i for i, o in enumerate(e.ordem) if o != e.spec["certa"])
                j.clicar(e.op_rects[errada].center)
                self.assertEqual(j.nome(), "RespostaErrada")
                j.botao("Tentar de novo")
            j.resolver()
            j.botao("Continuar viagem")
        self.assertEqual(j.nome(), "Fim")
        self.assertFalse(j.app.partida.ganhou)

    def test_esc_na_resposta_certa_nao_deixa_repetir(self):
        j = Jogador()
        j.app.novo_jogo()
        j.viajar("C")
        j.resolver()
        j.app.escape()
        self.assertEqual(j.nome(), "Mapa")
        self.assertIsNone(j.app.partida.desafio)
        self.assertEqual(j.app.partida.pontos, 10)

    def test_pistas_em_todos_os_desafios(self):
        for caminho in ("B", "BD", "BDG", "CFH"):
            j = Jogador()
            j.app.novo_jogo()
            for no in caminho:
                j.viajar(no)
                if no == caminho[-1]:
                    j.botao("Pista (−2)")
                    self.assertEqual(j.app.partida.desafio["pistas"], 1)
                    antes = j.app.partida.pontos
                    if j.app.ecra.tipo == "forma":
                        for letra in j.app.ecra.spec["alvo"][1:]:
                            j.tecla(0, letra)
                        j.botao("Confirmar")
                    else:
                        j.resolver()
                    self.assertEqual(j.app.partida.pontos, antes + 8)
                else:
                    j.resolver()
                j.botao("Continuar viagem")

    def test_explorar_e_quiz(self):
        j = Jogador()
        j.app.abrir_mapa()
        mapa = j.app.ecra
        j.quadro()
        j.clicar(mapa.mapa.ecra(20.9, -13.1))
        self.assertEqual(mapa.sel, "MOX")
        j.botao("Jogar «Onde fica?»")
        for _ in range(10):
            alvo = mapa.quiz.alvo
            from jogo import angola
            lon, lat = angola.PROVINCIAS[alvo]["rotulo"]
            if alvo == "LUA":
                lon, lat = 13.3, -8.95
            j.clicar(mapa.mapa.ecra(lon, lat))
            self.assertTrue(mapa.quiz.acertou, alvo)
            j.botao("Seguinte")
        self.assertTrue(mapa.quiz.fim)
        self.assertEqual(j.app.hist().recorde_mapa, 10)

    def test_arrastar_e_aproximar(self):
        j = Jogador()
        j.app.abrir_mapa()
        m = j.app.ecra.mapa
        ponto, antes = (400, 300), m.mundo((400, 300))
        j.app.tratar_evento(pygame.event.Event(pygame.MOUSEWHEEL, y=3), ponto)
        j.esperar(2)
        for a, b in zip(m.mundo(ponto), antes):
            self.assertAlmostEqual(a, b, places=2)
        antes = m.mundo((500, 350))
        for tipo, pos in ((pygame.MOUSEBUTTONDOWN, ponto), (pygame.MOUSEMOTION, (500, 350)),
                          (pygame.MOUSEBUTTONUP, (500, 350))):
            j.app.tratar_evento(pygame.event.Event(tipo, button=1, pos=pos), pos)
        self.assertNotEqual(m.mundo((500, 350)), antes)
        self.assertIsNone(j.app.ecra.sel)  # arrastar não escolhe uma província


class TestGravacao(unittest.TestCase):
    def setUp(self):
        self.pasta = tempfile.TemporaryDirectory()
        self.addCleanup(self.pasta.cleanup)
        self.f = Path(self.pasta.name) / "sub" / "gravacao.json"

    def test_continuar_a_meio_de_um_desafio(self):
        j = Jogador(self.f)
        j.app.definicoes["qualidade"] = "leve"
        j.app.novo_jogo()
        j.viajar("C")
        j.botao("Pista (−2)")
        fora = list(j.app.ecra.fora)
        j.app.sair()
        k = Jogador(self.f)
        self.assertEqual(k.app.definicoes["qualidade"], "leve")
        k.botao("Continuar")
        self.assertEqual(k.nome(), "Desafio")
        self.assertEqual(k.app.ecra.fora, fora)
        k.resolver()
        self.assertEqual(k.app.partida.pontos, 8)
        # fechar depois de acertar não deixa ganhar os pontos outra vez
        m = Jogador(self.f)
        self.assertIsNone(m.app.partida.desafio)
        m.botao("Continuar")
        self.assertEqual(m.nome(), "Mapa")
        self.assertEqual(m.app.partida.pontos, 8)

    def test_ficheiro_estragado_comeca_vazio(self):
        self.f.parent.mkdir()
        for texto in ("{", "[]", "{}", '{"jogadores": 3}', '{"definicoes": 1}',
                      json.dumps({"jogadores": ["A"], "sel": 7, "historico": {}}),
                      json.dumps({"jogadores": ["A"], "sel": 0, "historico": {},
                                  "partida": {"pos": "Z"}})):
            self.f.write_text(texto, encoding="utf-8")
            app = App(self.f)
            self.assertIsNone(app.partida)
            app.ir("quem")


if __name__ == "__main__":
    unittest.main()
