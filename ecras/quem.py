"""Ecrã 2: Quem está a jogar?"""

import math

import pygame

from ecras.base import Ecra
from ui import componentes as c
from ui import recursos, tema

CORES = [(tema.VERMELHO, tema.BRANCO), (tema.DOURADO, tema.PRETO),
         (tema.VERDE, tema.BRANCO), (tema.AZUL, tema.BRANCO), (tema.PRETO, tema.BRANCO)]


def desenhar_avatar(surf, centro, raio, bg, fg):
    pygame.draw.circle(surf, bg, centro, raio)
    cx, cy = centro
    pygame.draw.circle(surf, fg, (cx, cy - raio * 0.17), raio * 0.32)
    corpo = pygame.Rect(0, 0, raio * 1.5, raio * 1.1)
    corpo.midtop = (cx, cy + raio * 0.05)
    pygame.draw.ellipse(surf, fg, corpo)


class Quem(Ecra):
    nav_ativo = None

    def construir(self):
        self.cartoes = []
        contagem = len(self.app.jogadores) + \
            (1 if (not self.app.novo and len(self.app.jogadores) < 7) else 0) + \
            (1 if self.app.novo else 0)
        linhas = max(1, math.ceil(contagem / 4))
        gh = linhas * 216 + (linhas - 1) * 18
        topo = 176 + (600 - 176 - gh) // 2
        esq = 28 + (1224 - (4 * 264 + 3 * 18)) // 2  # 85
        self._pos = lambda i: (esq + (i % 4) * (264 + 18), topo + (i // 4) * (216 + 18))

        self.btn_criar = None
        self.btn_novo_rect = None
        self.criar_rect = None  # caixa de alcunha

        # botões inferiores
        self.botoes = [
            c.Botao((0, 628, 200, 66), "Voltar", lambda: self.app.ir("inicio"),
                    fundo=tema.BRANCO, cor_texto=tema.PRETO, borda=tema.PRETO,
                    esp_borda=3, raio=32, tamanho=23),
            c.Botao((0, 628, 260, 66), "Começar", self.app.novo_jogo,
                    fundo=tema.VERMELHO, cor_texto=tema.BRANCO, icone="ic_play",
                    raio=32, tamanho=23),
        ]
        voltar, comecar = self.botoes
        total = voltar.rect.width + 16 + comecar.rect.width
        x = 640 - total // 2
        voltar.rect.x = x
        comecar.rect.x = x + voltar.rect.width + 16

    def focaveis(self):
        return list(self.botoes)

    def tratar_evento(self, ev, pos):
        if self.app.novo and ev.type == pygame.KEYDOWN:
            if ev.key == pygame.K_RETURN:
                self.app.criar_jogador()
                return
            if ev.key == pygame.K_BACKSPACE:
                self.app.alcunha = self.app.alcunha[:-1]
                return
            if ev.unicode and ev.unicode.isprintable() and len(self.app.alcunha) < 12:
                self.app.alcunha += ev.unicode
                return
        super().tratar_evento(ev, pos)
        if ev.type == pygame.MOUSEBUTTONUP and ev.button == 1:
            for i in range(len(self.app.jogadores)):
                x, y = self._pos(i)
                if pygame.Rect(x, y, 264, 216).collidepoint(pos):
                    self.app.escolher_jogador(i)
                    return
            if self.btn_novo_rect and self.btn_novo_rect.collidepoint(pos):
                self.app.abrir_novo_jogador()
            elif self.criar_rect and self.criar_rect.collidepoint(pos):
                # clicar no botão verde de confirmar
                conf = pygame.Rect(self.criar_rect.x + 18, self.criar_rect.bottom - 68,
                                   self.criar_rect.width - 36, 50)
                if conf.collidepoint(pos):
                    self.app.criar_jogador()

    def desenhar(self, surf):
        c.texto(surf, "Quem está a jogar?", (640, 110), tema.FREDOKA_BOLD, 38,
                tema.PRETO, ancora="midtop")

        for i, nome in enumerate(self.app.jogadores):
            x, y = self._pos(i)
            rect = pygame.Rect(x, y, 264, 216)
            sel = i == self.app.sel
            pygame.draw.rect(surf, tema.BRANCO, rect, border_radius=26)
            if sel:
                pygame.draw.rect(surf, tema.PRETO, rect, width=5, border_radius=26)
            bg, fg = CORES[i % 5]
            desenhar_avatar(surf, (rect.centerx, y + 86), 42, bg, fg)
            c.texto(surf, nome, (rect.centerx, y + 158), tema.FREDOKA_SEMI, 23,
                    tema.PRETO, ancora="midtop")
            if sel:
                badge = (rect.right - 30, y + 30)
                pygame.draw.circle(surf, tema.VERDE, badge, 18)
                ic = recursos.icone("ic_certo", 22, tema.BRANCO)
                surf.blit(ic, ic.get_rect(center=badge))

        idx = len(self.app.jogadores)
        self.btn_novo_rect = None
        self.criar_rect = None
        if not self.app.novo and len(self.app.jogadores) < 7:
            x, y = self._pos(idx)
            self.btn_novo_rect = pygame.Rect(x, y, 264, 216)
            self._cartao_novo(surf, self.btn_novo_rect)
        if self.app.novo:
            x, y = self._pos(idx)
            self.criar_rect = pygame.Rect(x, y, 264, 216)
            self._caixa_alcunha(surf, self.criar_rect)

        for b in self.botoes:
            b.desenhar(surf)

    def _cartao_novo(self, surf, rect):
        # contorno tracejado simples
        pygame.draw.rect(surf, tema.CINZA, rect, width=4, border_radius=26)
        desenhar_avatar_sq = None
        cx = rect.centerx
        sq = (cx, rect.y + 86)
        pygame.draw.circle(surf, tema.PRETO, sq, 42)
        ic = recursos.icone("ic_mais", 44, tema.BRANCO)
        surf.blit(ic, ic.get_rect(center=sq))
        c.texto(surf, "Novo jogador", (cx, rect.y + 158), tema.FREDOKA_SEMI, 23,
                tema.PRETO, ancora="midtop")

    def _caixa_alcunha(self, surf, rect):
        pygame.draw.rect(surf, tema.BRANCO, rect, border_radius=26)
        pygame.draw.rect(surf, tema.DOURADO, rect, width=5, border_radius=26)
        c.texto(surf, "Alcunha", (rect.x + 18, rect.y + 24), tema.FREDOKA_SEMI, 21,
                tema.PRETO)
        campo = pygame.Rect(rect.x + 18, rect.y + 58, rect.width - 36, 52)
        pygame.draw.rect(surf, tema.BRANCO, campo, border_radius=16)
        pygame.draw.rect(surf, tema.PRETO, campo, width=3, border_radius=16)
        texto = self.app.alcunha + ("|" if (pygame.time.get_ticks() // 500) % 2 else "")
        c.texto(surf, texto, (campo.x + 14, campo.centery), tema.NUNITO_BOLD, 21,
                tema.PRETO, ancora="midleft")
        conf = pygame.Rect(rect.x + 18, rect.bottom - 68, rect.width - 36, 50)
        ativo = bool(self.app.alcunha.strip())
        pygame.draw.rect(surf, tema.VERDE if ativo else tema.BEGE_BOTAO, conf,
                         border_radius=25)
        ic = recursos.icone("ic_certo", 28, tema.BRANCO if ativo else tema.BEGE_TEXTO)
        surf.blit(ic, ic.get_rect(center=conf.center))
