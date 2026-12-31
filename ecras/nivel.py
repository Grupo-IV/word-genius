"""Ecrã: escolher o nível. Ganhar uma viagem abre o nível seguinte."""

import pygame

from ecras.base import Ecra
from jogo import config
from ui import componentes as c
from ui import desenho, recursos, tema

TEXTOS = {
    1: ("O Kandengue segue o caminho mais curto.",
        ["Pistas sem limite", "Estradas livres de chuva"]),
    2: ("O Kandengue pensa na tua melhor jogada e usa 1 armadilha.",
        ["1 pista por desafio", "Chuva em 2 estradas",
         "3 acertos seguidos atrasam-no"]),
    3: ("O Kandengue aprende com as tuas escolhas e usa 2 armadilhas.",
        ["Sem pistas", "Chuva em 3 estradas",
         "2 acertos seguidos atrasam-no"]),
}
CORES = {1: tema.VERDE, 2: tema.DOURADO, 3: tema.VERMELHO}


class CartaoNivel(c.Botao):
    def __init__(self, rect, app, nivel, aberto):
        super().__init__(rect, "", lambda: self._escolher(), fundo=tema.BRANCO, raio=26,
                         nome=f"nivel{nivel}", inativo=not aberto)
        self.app, self.nivel, self.aberto = app, nivel, aberto

    def _escolher(self):
        self.app.nivel = self.nivel

    def desenhar(self, surf):
        r, n = self.rect, self.nivel
        frase, lista = TEXTOS[n]
        cor = tema.PRETO if self.aberto else tema.CINZA
        desenho.rect(surf, tema.BRANCO if self.aberto else tema.BEGE_CLARO, r, border_radius=26)
        if self.app.nivel == n:
            desenho.rect(surf, tema.PRETO, r, width=5, border_radius=26)
        elif self.focado:
            desenho.rect(surf, tema.FOCO, r, width=4, border_radius=26)
        selo = (r.x + 60, r.y + 62)
        desenho.circle(surf, CORES[n] if self.aberto else tema.CINZA_CLARO, selo, 34)
        c.texto(surf, n, selo, tema.FREDOKA_BOLD, 38,
                tema.PRETO if n == 2 or not self.aberto else tema.BRANCO, ancora="center")
        c.texto(surf, config.NIVEIS[n]["nome"], (r.x + 110, selo[1]), tema.FREDOKA_BOLD, 32,
                cor, ancora="midleft")
        c.texto_multilinha(surf, frase, (r.x + 28, r.y + 122), tema.NUNITO_BOLD, 21, cor,
                           r.width - 56, entrelinha=1.3)
        for i, s in enumerate(lista):
            y = r.y + 230 + i * 32
            desenho.circle(surf, CORES[n] if self.aberto else tema.CINZA_CLARO, (r.x + 36, y), 6)
            c.texto(surf, s, (r.x + 54, y), tema.NUNITO_BOLD, 18, cor, ancora="midleft")
        if not self.aberto:
            c.texto(surf, f"Ganha o nível {n - 1} para abrir", (r.centerx, r.bottom - 32),
                    tema.NUNITO_XBOLD, 18, tema.CINZA, ancora="center")
        elif self.app.nivel == n:
            badge = (r.right - 34, r.y + 34)
            desenho.circle(surf, tema.VERDE, badge, 18)
            ic = recursos.icone("ic_certo", 22, tema.BRANCO)
            surf.blit(ic, ic.get_rect(center=badge))


class Nivel(Ecra):
    nav_ativo = None

    def construir(self):
        aberto = self.app.historico[self.app.sel].nivel_max
        self.botoes = [CartaoNivel(pygame.Rect(85 + i * 376, 200, 358, 370), self.app, n,
                                   n <= aberto) for i, n in enumerate(config.NIVEIS)]
        self.botoes += [
            c.Botao((402, 628, 200, 66), "Voltar", lambda: self.app.ir("quem"),
                    fundo=tema.BRANCO, cor_texto=tema.PRETO, borda=tema.PRETO,
                    esp_borda=3, raio=32, tamanho=23),
            c.Botao((618, 628, 260, 66), "Começar", self.app.comecar_viagem,
                    icone="ic_play", raio=32, tamanho=23),
            c.Botao((995, 112, 200, 48), "Demonstração", lambda: self.app.ir("demo"),
                    fundo=tema.BRANCO, cor_texto=tema.PRETO, borda=tema.PRETO,
                    esp_borda=2, raio=24, tamanho=18)]

    def desenhar(self, surf):
        c.texto(surf, "Escolhe o nível", (640, 116), tema.FREDOKA_BOLD, 38, tema.PRETO,
                ancora="midtop")
        super().desenhar(surf)
