"""Ecrã 15: Progresso."""

import pygame

from ecras.base import Ecra
from ecras.resultado import fluxo_chips
from ia import previsao
from jogo import desafios
from ui import componentes as c
from ui import desenho, recursos, tema


class Progresso(Ecra):
    nav_ativo = "Progresso"

    def construir(self):
        self.jog = self.app.partida.jogador if self.app.partida else self.app.sel
        self.hist = self.app.hist()
        self.dom = pygame.Rect(28, 164, 540, 256)
        self.barras = pygame.Rect(586, 164, 666, 256)
        self.dif = pygame.Rect(28, 438, 540, 256)
        self.prev = pygame.Rect(586, 438, 666, 256)

    def _chips(self, surf, rect, titulo, cor, icone, bg, palavras):
        desenho.rect(surf, tema.BRANCO, rect, border_radius=26)
        ic = recursos.icone(icone, 30, cor)
        surf.blit(ic, (rect.x + 24, rect.y + 24))
        c.texto(surf, titulo, (rect.x + 24 + 42, rect.y + 24 + 15), tema.FREDOKA_SEMI,
                24, cor, ancora="midleft")
        zona = pygame.Rect(rect.x + 24, rect.y + 80, rect.width - 48, rect.height - 100)
        fluxo_chips(surf, zona, [(w, desafios.significado(w)) for w in palavras], bg,
                    zona.y)

    def desenhar(self, surf):
        c.texto(surf, "Progresso", (28, 124), tema.FREDOKA_BOLD, 34, tema.PRETO,
                ancora="midleft")
        nome = self.app.jogadores[self.jog]
        w = recursos.fonte(tema.NUNITO_XBOLD, 18).size(nome)[0] + 40
        chip = pygame.Rect(1252 - w, 103, w, 42)
        desenho.rect(surf, tema.PRETO, chip, border_radius=21)
        c.texto(surf, nome, chip.center, tema.NUNITO_XBOLD, 18, tema.BRANCO,
                ancora="center")

        self._chips(surf, self.dom, "Palavras dominadas", tema.VERDE_TEXTO, "ic_certo",
                    tema.VERDE_SUAVE, self.hist.dominadas())
        self._chips(surf, self.dif, "Palavras difíceis", tema.VERMELHO_ESCURO,
                    "ic_errado", tema.ROSA_SUAVE, self.hist.dificeis())
        self._barras(surf)
        self._previsao(surf)

    def _barras(self, surf):
        r = self.barras
        desenho.rect(surf, tema.BRANCO, r, border_radius=26)
        c.texto(surf, "Respostas certas por jogo", (r.x + 28, r.y + 24),
                tema.FREDOKA_SEMI, 24, tema.PRETO)
        base = r.bottom - 54
        desenho.rect(surf, tema.PRETO, (r.x + 28, base, r.width - 56, 3))
        jogos = self.hist.jogos[-8:]
        if not jogos:
            c.texto(surf, "—", (r.x + 28, base - 30), tema.NUNITO_BOLD, 24, tema.PRETO)
            return
        x = r.x + 28
        for i, n in enumerate(jogos):
            alt = max(4, n * 24)
            barra = pygame.Rect(x, base - alt, 56, alt)
            desenho.rect(surf, tema.AZUL, barra,
                             border_top_left_radius=10, border_top_right_radius=10)
            c.texto(surf, n, (x + 28, base - alt - 14), tema.FREDOKA_BOLD, 21,
                    tema.PRETO, ancora="center")
            c.texto(surf, i + 1, (x + 28, base + 16), tema.NUNITO_BOLD, 18, tema.PRETO,
                    ancora="center")
            x += 56 + 22

    def _previsao(self, surf):
        r = self.prev
        desenho.rect(surf, tema.BRANCO, r, border_radius=26)
        kota = recursos.figura("kota.png", (76, 76))
        surf.blit(kota, (r.x + 28, r.y + 24))
        c.texto(surf, "O jogo prevê que podes errar", (r.x + 28 + 92, r.y + 36),
                tema.FREDOKA_SEMI, 24, tema.PRETO, ancora="midleft")
        c.texto(surf, "Calculado com as tuas respostas", (r.x + 28 + 92, r.y + 36 + 26),
                tema.NUNITO_BOLD, 17, tema.PRETO, ancora="midleft")
        y = r.y + 150
        itens = previsao.probabilidades(self.hist)
        if not itens:
            c.texto(surf, "Joga uma partida para veres a previsão.", (r.x + 28, y),
                    tema.NUNITO_BOLD, 20, tema.CINZA, ancora="midleft")
        for item in itens:
            c.texto(surf, item["palavra"], (r.x + 28, y), tema.FREDOKA_BOLD, 24,
                    tema.PRETO, ancora="midleft")
            trilho = pygame.Rect(r.x + 190, y - 12, r.width - 190 - 90, 24)
            desenho.rect(surf, tema.BEGE, trilho, border_radius=12)
            cheio = pygame.Rect(trilho.x, trilho.y, int(trilho.width * item["valor"] / 100), 24)
            desenho.rect(surf, tema.VERMELHO, cheio, border_radius=12)
            c.texto(surf, f"{item['valor']}%", (r.right - 28, y), tema.FREDOKA_BOLD, 24,
                    tema.PRETO, ancora="midright")
            y += 44
