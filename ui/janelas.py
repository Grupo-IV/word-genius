"""Modais (janelas): base e Pausa/Definições.

Os modais são desenhados por cima do ecrã, com um véu escuro atrás. As
janelas de entrada na paragem e de respostas são acrescentadas nas etapas
do mapa e dos desafios.
"""

import pygame

from jogo import config
from ui import componentes as c
from ui import recursos, tema


class Modal:
    def __init__(self, app):
        self.app = app
        self.botoes: list[c.Botao] = []
        self.construir()
        self.foco = c.GestorFoco(self.botoes)

    def construir(self):
        pass

    def tratar_evento(self, ev, pos):
        if self.foco.tratar_evento(ev):
            return
        for b in self.botoes:
            b.clicado(ev, pos)

    def desenhar(self, surf):
        veu = pygame.Surface((config.LARGURA, config.ALTURA), pygame.SRCALPHA)
        veu.fill(tema.MODAL_VEU)
        surf.blit(veu, (0, 0))
        self.desenhar_dialogo(surf)
        for b in self.botoes:
            b.desenhar(surf)

    def desenhar_dialogo(self, surf):
        pass


class Pausa(Modal):
    LARG = 520

    def __init__(self, app):
        self.rect = pygame.Rect((config.LARGURA - self.LARG) // 2, 102, self.LARG, 516)
        self.som_rect = pygame.Rect(self.rect.x + 36, self.rect.y + 84,
                                    self.LARG - 72, 72)
        self.mus_rect = self.som_rect.move(0, 86)
        super().__init__(app)

    def construir(self):
        px = self.rect.x + 36
        larg = self.LARG - 72
        y = self.mus_rect.bottom + 20
        self.botoes = [
            c.Botao((px, y, larg, 64), "Continuar", self.app.fechar_modal,
                    icone="ic_play", raio=32, tamanho=23),
            c.Botao((px, y + 78, larg, 64), "Como se joga", self.app.como_se_joga,
                    fundo=tema.BRANCO, cor_texto=tema.PRETO, borda=tema.PRETO,
                    esp_borda=3, raio=32, tamanho=23),
            c.Botao((px, y + 156, larg, 64), "Sair para o Início",
                    lambda: self.app.ir("inicio"), fundo=tema.BRANCO,
                    cor_texto=tema.PRETO, borda=tema.PRETO, esp_borda=3, raio=32,
                    tamanho=23),
        ]

    def tratar_evento(self, ev, pos):
        if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
            if self.som_rect.collidepoint(pos):
                self.app.alternar_som()
                return
            if self.mus_rect.collidepoint(pos):
                self.app.alternar_musica()
                return
        super().tratar_evento(ev, pos)

    def _linha_toggle(self, surf, rect, icone, rotulo, ligado):
        pygame.draw.rect(surf, tema.BEGE_CLARO, rect, border_radius=22)
        ic = recursos.icone(icone, 30, tema.PRETO)
        surf.blit(ic, ic.get_rect(midleft=(rect.x + 22, rect.centery)))
        c.texto(surf, rotulo, (rect.x + 22 + 30 + 16, rect.centery),
                tema.FREDOKA_SEMI, 24, tema.PRETO, ancora="midleft")
        tw, th, r = 84, 44, 36
        trilho = pygame.Rect(rect.right - 22 - tw, rect.centery - th // 2, tw, th)
        pygame.draw.rect(surf, tema.VERDE if ligado else tema.CINZA_CLARO, trilho,
                         border_radius=22)
        cx = trilho.right - 4 - r // 2 if ligado else trilho.x + 4 + r // 2
        pygame.draw.circle(surf, tema.BRANCO, (cx, trilho.centery), r // 2)
        marca = recursos.icone("ic_certo" if ligado else "ic_errado", 22, tema.PRETO)
        surf.blit(marca, marca.get_rect(center=(cx, trilho.centery)))

    def desenhar_dialogo(self, surf):
        pygame.draw.rect(surf, tema.BRANCO, self.rect, border_radius=34)
        c.texto(surf, "Definições", (self.rect.x + 36, self.rect.y + 34),
                tema.FREDOKA_BOLD, 36, tema.PRETO)
        self._linha_toggle(surf, self.som_rect, "ic_ouvir", "Som", self.app.som)
        self._linha_toggle(surf, self.mus_rect, "ic_musica", "Música", self.app.musica)
