"""Ecrã 1: Início."""

import pygame

from ecras.base import Ecra
from ui import componentes as c
from ui import desenho, recursos, tema


class Inicio(Ecra):
    nav_ativo = "Início"

    def construir(self):
        self.esq = pygame.Rect(28, 92, 484, 602)
        self.dir = pygame.Rect(534, 92, 718, 602)
        self.cena = pygame.Rect(534, 92, 718, 452)
        px = self.esq.x + 40
        larg = self.esq.width - 80
        em_curso = self.app.partida is not None and not self.app.partida.fim
        self.botoes = [
            c.Botao((px, 456, larg, 60), "Novo jogo", lambda: self.app.ir("quem"),
                    fundo=tema.BRANCO, cor_texto=tema.VERMELHO_ESCURO,
                    icone="ic_mais", cor_icone=tema.VERMELHO_ESCURO,
                    ficheiro=tema.FREDOKA_SEMI, tamanho=25, raio=32),
            c.Botao((px, 527, larg, 60), "Continuar", self.app.retomar,
                    fundo=tema.DOURADO, cor_texto=tema.PRETO, icone="ic_play",
                    cor_icone=tema.PRETO, ficheiro=tema.FREDOKA_SEMI, tamanho=25,
                    raio=32, inativo=not em_curso, estilo_inativo="bt"),
            c.Botao((px, 598, larg, 60), "Demonstração", lambda: self.app.ir("demo"),
                    fundo=tema.PRETO, cor_texto=tema.BRANCO, icone="ic_caminho",
                    cor_icone=tema.BRANCO, ficheiro=tema.FREDOKA_SEMI, tamanho=25,
                    raio=32),
        ]
        # cartões de acesso rápido
        w = 169
        y, h = 562, 132
        dados = [
            ("ic_dicionario", tema.AMARELO_SUAVE, tema.DOURADO_TEXTO, "Dicionário",
             lambda: self.app.ir("dicionario")),
            ("ic_progresso", tema.ROSA_SUAVE, tema.VERMELHO_ESCURO, "Progresso",
             lambda: self.app.ir("progresso")),
            ("ic_como", tema.VERDE_SUAVE, tema.VERDE_TEXTO, "Como se joga",
             self.app.como_se_joga),
            ("ic_definicoes", tema.BEGE, tema.PRETO, "Definições",
             self.app.abrir_pausa),
        ]
        self.cartoes = []
        for i, (ic, bg, fg, rot, cb) in enumerate(dados):
            rect = pygame.Rect(self.dir.x + i * (w + 14), y, w, h)
            self.cartoes.append((rect, ic, bg, fg, rot, cb))

    def tratar_evento(self, ev, pos):
        super().tratar_evento(ev, pos)
        if ev.type == pygame.MOUSEBUTTONUP and ev.button == 1:
            for rect, _ic, _bg, _fg, _rot, cb in self.cartoes:
                if rect.collidepoint(pos):
                    cb()

    def _zigzag(self, surf, x, y):
        for i in range(7):
            bx = x + i * 56
            desenho.polygon(surf, tema.DOURADO,
                                [(bx, y + 19), (bx + 14, y), (bx + 28, y + 19)])
            desenho.polygon(surf, tema.PRETO,
                                [(bx + 28, y), (bx + 56, y), (bx + 42, y + 18)])

    def desenhar(self, surf):
        # painel esquerdo
        desenho.rect(surf, tema.VERMELHO, self.esq, border_radius=30)
        px = self.esq.x + 40
        y = c.texto_multilinha(surf, "Word Genius Angola", (px, 136),
                               tema.FREDOKA_BOLD, 72, tema.BRANCO,
                               self.esq.width - 80, entrelinha=1.0)
        c.texto(surf, "A Viagem das Palavras", (px, y + 14),
                tema.FREDOKA_MEDIO, 29, tema.BRANCO)
        self._zigzag(surf, px, y + 60)

        # painel direito: cena
        img = recursos.imagem_cobrir_arredondada("inicio_cena.png",
                                                 self.cena.width, self.cena.height, 30)
        surf.blit(img, self.cena.topleft)

        # cartões
        for rect, ic, bg, fg, rot, _cb in self.cartoes:
            fundo = c.escurecer(tema.BRANCO, 0.94) if rect.collidepoint(c.RATO) else tema.BRANCO
            desenho.rect(surf, fundo, rect, border_radius=26)
            total = 52 + 10 + 24
            sq_y = rect.centery - total // 2
            sq = pygame.Rect(rect.centerx - 26, sq_y, 52, 52)
            desenho.rect(surf, bg, sq, border_radius=16)
            icone = recursos.icone(ic, 30, fg)
            surf.blit(icone, icone.get_rect(center=sq.center))
            c.texto(surf, rot, (rect.centerx, sq.bottom + 10 + 12),
                    tema.FREDOKA_SEMI, 19, tema.PRETO, ancora="center")

        for b in self.botoes:
            b.desenhar(surf)
