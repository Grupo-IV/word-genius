"""Abertura: logótipo do Grupo 4, depois o título do jogo com o carregamento."""

import pygame

from ecras.base import Ecra
from jogo import config
from ui import componentes as c
from ui import desenho, recursos, tema
from ui.mapa_angola import atlas

LOGO_ENTRA, LOGO_FICA, LOGO_SAI = 0.9, 2.6, 3.1   # segundos
CARREGAR_MIN = 1.6


class Abertura(Ecra):
    sem_barra = True

    def construir(self):
        self.t = 0.0
        self.fase = "logo"
        self.tocou = False
        self.pendentes = recursos.precarregar()
        self.total = len(list(config.IMAGENS.glob("*.png")))
        self.lidas = 0

    def pronto(self):
        return (self.fase == "titulo" and self.pendentes is None
                and self.t >= CARREGAR_MIN)

    def saltar(self):
        if self.fase == "logo":
            self.fase, self.t = "titulo", 0.0
            self.app.audio.actualizar_musica()
        elif self.pronto():
            self.app.audio.tocar("viagem")
            self.app.ir("inicio")

    def tratar_evento(self, ev, pos):
        if ev.type == pygame.KEYDOWN or (ev.type == pygame.MOUSEBUTTONUP and ev.button == 1):
            self.saltar()

    def actualizar(self, dt):
        self.t += dt
        if not self.tocou:
            self.tocou = True
            self.app.audio.tocar("abertura")
        if self.pendentes is not None:
            if next(self.pendentes, None) is None:
                atlas(False)  # prepara as duas versões do mapa
                atlas(True)
                self.pendentes = None
            else:
                self.lidas += 1
        if self.fase == "logo" and self.t >= LOGO_SAI:
            self.saltar()

    def desenhar(self, surf):
        (self._logo if self.fase == "logo" else self._titulo)(surf)

    # -- Grupo 4 --
    def _logo(self, surf):
        k = min(1.0, self.t / LOGO_ENTRA)
        suave = 1 - (1 - k) ** 3
        lado = 2 * round((230 + 70 * suave) / 2)
        logo = recursos.figura("logo_grupo4.png", (lado, lado))
        surf.blit(logo, logo.get_rect(center=(640, 300)))
        c.texto(surf, "Grupo 4", (640, 520), tema.FREDOKA_BOLD, 56, (20, 98, 92),
                ancora="center")
        c.texto(surf, "apresenta", (640, 572), tema.NUNITO_BOLD, 24, tema.CINZA,
                ancora="center")
        fora = 1 - suave
        if self.t > LOGO_FICA:
            fora = min(1.0, (self.t - LOGO_FICA) / (LOGO_SAI - LOGO_FICA))
        desenho.veu(surf, tema.FUNDO, int(255 * fora))

    # -- título --
    def _titulo(self, surf):
        surf.blit(recursos.imagem_cobrir_arredondada("abertura_cena.png", 1280, 720, 0),
                  (0, 0))
        k = 1 - (1 - min(1.0, self.t / 0.8)) ** 3
        x = round(84 - 50 * (1 - k))
        logotipo(surf, (x + 40, 74), 1.6)
        c.texto(surf, "Word Genius", (x, 214), tema.FREDOKA_BOLD, 88, tema.PRETO,
                ancora="midleft")
        c.texto(surf, "Angola", (x, 304), tema.FREDOKA_BOLD, 88, tema.VERMELHO,
                ancora="midleft")
        c.texto(surf, "A Viagem das Palavras", (x + 4, 374), tema.FREDOKA_MEDIO, 31,
                tema.PRETO, ancora="midleft")

        if self.pronto():
            b = pygame.Rect(84, 562, 250, 72)
            if b.collidepoint(c.RATO):
                b.inflate_ip(8, 4)
            desenho.rect(surf, tema.VERMELHO, b, border_radius=36)
            ic = recursos.icone("ic_play", 26, tema.BRANCO)
            surf.blit(ic, ic.get_rect(center=(b.x + 62, b.centery)))
            c.texto(surf, "Começar", (b.x + 88, b.centery), tema.FREDOKA_SEMI, 28,
                    tema.BRANCO, ancora="midleft")
            c.texto(surf, "ou carrega numa tecla", (356, 598), tema.NUNITO_BOLD, 18,
                    tema.CREME, ancora="midleft")
        else:
            fracao = min(self.lidas / max(1, self.total), self.t / CARREGAR_MIN, 1.0)
            c.texto(surf, "A preparar a viagem…", (84, 580), tema.NUNITO_BOLD, 18,
                    tema.CREME, ancora="midleft")
            desenho.rect(surf, (20, 74, 52), (84, 602, 320, 10), border_radius=5)
            desenho.rect(surf, tema.DOURADO, (84, 602, max(10, 320 * fracao), 10),
                         border_radius=5)
        c.texto(surf, "Grupo 4", (84, 684), tema.NUNITO_XBOLD, 16, tema.CREME,
                ancora="midleft")
        if self.t < 0.5:
            desenho.veu(surf, tema.FUNDO, int(255 * (1 - self.t / 0.5)))


def logotipo(surf, topo, k):
    """Logótipo do jogo desenhado em vectores (``topo`` = meio do lado de cima)."""
    ox, oy = topo[0] - 25 * k, topo[1]

    def p(x, y):
        return ox + x * k, oy + y * k
    desenho.circle(surf, tema.PRETO, p(25, 25), 25 * k)
    desenho.polygon(surf, tema.DOURADO, [p(*q) for q in
                    ((9, 12), (41, 12), (41, 34), (27.5, 34), (17, 43), (17, 34), (9, 34))])
    pts = [p(*q) for q in ((14, 30), (20, 17), (25, 27), (30, 17), (36, 30))]
    for a, b in zip(pts, pts[1:]):
        desenho.line(surf, tema.VERMELHO, a, b, 4 * k)
