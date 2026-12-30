"""Ecrã 13: Resultado."""

import pygame

from ecras.base import Ecra
from ia import astar
from jogo import config, desafios
from ui import componentes as c
from ui import desenho, recursos, tema


def chip_palavra(surf, x, y, palavra, significado, bg):
    pw = recursos.fonte(tema.FREDOKA_BOLD, 21).size(palavra)[0]
    sw = recursos.fonte(tema.NUNITO_BOLD, 19).size(significado)[0]
    larg = 16 + pw + 6 + sw + 16
    rect = pygame.Rect(x, y, larg, 36)
    desenho.rect(surf, bg, rect, border_radius=18)
    c.texto(surf, palavra, (x + 16, rect.centery), tema.FREDOKA_BOLD, 21, tema.PRETO,
            ancora="midleft")
    c.texto(surf, significado, (x + 16 + pw + 6, rect.centery), tema.NUNITO_BOLD, 19,
            tema.PRETO, ancora="midleft")
    return larg


def fluxo_chips(surf, rect, palavras_signif, bg, topo):
    x, y = rect.x, topo
    for palavra, sig in palavras_signif:
        larg = recursos.fonte(tema.FREDOKA_BOLD, 21).size(palavra)[0] + \
            recursos.fonte(tema.NUNITO_BOLD, 19).size(sig)[0] + 38
        if x + larg > rect.right and x > rect.x:
            x = rect.x
            y += 46
            if y + 36 > rect.bottom:  # não cabem mais: diz quantas faltam
                mostradas = palavras_signif.index((palavra, sig))
                c.texto(surf, f"+{len(palavras_signif) - mostradas}", (rect.right, topo - 42),
                        tema.FREDOKA_SEMI, 21, tema.CINZA, ancora="midright")
                return
        chip_palavra(surf, x, y, palavra, sig, bg)
        x += larg + 10
    if not palavras_signif:
        c.texto(surf, "—", (rect.x, topo), tema.NUNITO_BOLD, 24, tema.PRETO)


class Resultado(Ecra):
    nav_ativo = None

    def construir(self):
        self.botoes = [
            c.Botao((0, 0, 200, 60), "Início", lambda: self.app.ir("inicio"),
                    fundo=tema.BRANCO, cor_texto=tema.PRETO, borda=tema.PRETO,
                    esp_borda=3, raio=32, tamanho=21),
            c.Botao((0, 0, 230, 60), "Progresso", lambda: self.app.ir("progresso"),
                    fundo=tema.BRANCO, cor_texto=tema.PRETO, borda=tema.PRETO,
                    esp_borda=3, raio=32, tamanho=21),
            c.Botao((0, 0, 260, 60), "Jogar de novo", self.app.comecar_outra,
                    fundo=tema.VERMELHO, cor_texto=tema.BRANCO, icone="ic_play",
                    raio=32, tamanho=21),
        ]
        p = self.app.partida
        if p.ganhou and p.nivel + 1 in config.NIVEIS:
            self.botoes[-1] = c.Botao((0, 0, 220, 60), "Jogar de novo", self.app.comecar_outra,
                                      fundo=tema.BRANCO, cor_texto=tema.PRETO,
                                      borda=tema.PRETO, esp_borda=3, raio=32, tamanho=21)
            self.botoes.append(c.Botao(
                (0, 0, 220, 60), f"Ir ao nível {p.nivel + 1}",
                lambda: self.app.comecar_outra(p.nivel + 1), icone="ic_play", raio=32,
                tamanho=21))
        total = sum(b.rect.width for b in self.botoes) + 16 * (len(self.botoes) - 1)
        x = 640 - total // 2
        for b in self.botoes:
            b.rect.topleft = (x, 648)
            x += b.rect.width + 16

    def _rota(self, surf, caminho, custos, cx, cy):
        """Desenha a rota (círculos de região com custos) terminando em cx (direita)."""
        itens = []
        for i, no in enumerate(caminho):
            reg = tema.REGIOES[self.app.mapa.regiao(no)]
            custo = custos[i - 1] if i > 0 else None
            itens.append((reg, custo))
        larg = len(itens) * 54 + (len(itens) - 1) * 74
        x = cx - larg
        for reg, custo in itens:
            if custo is not None:
                trilho = pygame.Rect(x - 74, cy - 4, 74, 8)
                desenho.rect(surf, tema.CINZA_CLARO, trilho)
                badge = (trilho.x + 37, cy)
                desenho.circle(surf, tema.BRANCO, badge, 15)
                desenho.circle(surf, tema.PRETO, badge, 15, 3)
                c.texto(surf, custo, badge, tema.FREDOKA_BOLD, 17, tema.PRETO,
                        ancora="center")
            desenho.circle(surf, reg["bg"], (x + 27, cy), 27)
            ic = recursos.icone(reg["icone"], 33, reg["fg"])
            surf.blit(ic, ic.get_rect(center=(x + 27, cy)))
            x += 54 + 74

    def desenhar(self, surf):
        p = self.app.partida
        # topo: pontos + aprendidas + rever
        pontos = pygame.Rect(28, 98, 290, 300)
        desenho.rect(surf, tema.PRETO, pontos, border_radius=26)
        est = recursos.figura("estrela.png", (46, 46))
        surf.blit(est, est.get_rect(center=(pontos.centerx, pontos.y + 70)))
        c.texto(surf, p.pontos, (pontos.centerx, pontos.centery + 10), tema.FREDOKA_BOLD,
                92, tema.DOURADO, ancora="center")
        c.texto(surf, "Pontos", (pontos.centerx, pontos.bottom - 50), tema.FREDOKA_SEMI,
                26, tema.BRANCO, ancora="center")

        apr = pygame.Rect(pontos.right + 18, 98, (1224 - 290 - 2 * 18) // 2, 300)
        self._painel_palavras(surf, apr, "Palavras aprendidas", tema.VERDE_TEXTO,
                              "ic_certo", tema.VERDE_SUAVE,
                              [(w, desafios.significado(w)) for w in p.aprendidas_finais()])
        rev = apr.move(apr.width + 18, 0)
        self._painel_palavras(surf, rev, "Palavras a rever", tema.VERMELHO_ESCURO,
                              "ic_errado", tema.ROSA_SUAVE,
                              [(w, desafios.significado(w)) for w in p.rever])

        # caminhos
        cam = pygame.Rect(28, 412, 1224, 170)
        desenho.rect(surf, tema.BRANCO, cam, border_radius=26)
        c.texto(surf, f"O teu caminho: {p.custo_caminho()} turnos", (cam.x + 30, cam.y + 30),
                tema.FREDOKA_SEMI, 23, tema.PRETO, ancora="midleft")
        if p.erros:
            s = "turno" if p.erros == 1 else "turnos"
            c.texto(surf, f"Perdeste {p.erros} {s}", (cam.x + 30, cam.y + 52),
                    tema.NUNITO_BOLD, 18, tema.VERMELHO_ESCURO, ancora="midleft")
        self._rota(surf, p.caminho, p.custos, cam.right - 30, cam.y + 42)
        desenho.rect(surf, tema.BEGE_LINHA2, (cam.x + 20, cam.centery, cam.width - 40, 2))
        c.texto(surf, f"Melhor caminho: {p.custo_melhor} turnos", (cam.x + 30, cam.bottom - 40),
                tema.FREDOKA_SEMI, 23, tema.PRETO, ancora="midleft")
        if p.nivel > 1:
            c.texto(surf, "sem chuva nem armadilhas", (cam.x + 30, cam.bottom - 16),
                    tema.NUNITO_BOLD, 17, tema.CINZA, ancora="midleft")
        melhor = astar.melhor_caminho(self.app.mapa)
        self._rota(surf, melhor, [self.app.mapa.custo(a, b) for a, b in
                                  zip(melhor, melhor[1:])], cam.right - 30, cam.bottom - 40)

        for b in self.botoes:
            b.desenhar(surf)

    def _painel_palavras(self, surf, rect, titulo, cor_titulo, icone, bg, chips):
        desenho.rect(surf, tema.BRANCO, rect, border_radius=26)
        ic = recursos.icone(icone, 30, cor_titulo)
        surf.blit(ic, (rect.x + 24, rect.y + 24))
        c.texto(surf, titulo, (rect.x + 24 + 42, rect.y + 24 + 15), tema.FREDOKA_SEMI,
                24, cor_titulo, ancora="midleft")
        zona = pygame.Rect(rect.x + 24, rect.y + 80, rect.width - 48, rect.height - 100)
        fluxo_chips(surf, zona, chips, bg, zona.y)
