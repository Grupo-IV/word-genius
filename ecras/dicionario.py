"""Ecrã 14: Dicionário (pesquisa, filtro por tema e deslocamento)."""

import unicodedata

import pygame

from ecras.base import Ecra
from jogo import desafios
from ui import componentes as c
from ui import desenho, recursos, tema

CORES = {"animais": tema.DOURADO, "natureza": tema.VERDE, "casa": tema.VERMELHO,
         "pessoas": tema.AZUL, "accoes": tema.PRETO, "vida": tema.CINZA}
ALT_LINHA = 57
LINHAS = 7       # linhas visíveis
COLS = [(0.30, "Palavra"), (0.25, "Significado"), (0.22, "Plural"), (0.23, "Tema")]


def sem_acentos(texto: str) -> str:
    return "".join(ch for ch in unicodedata.normalize("NFD", texto)
                   if unicodedata.category(ch) != "Mn").lower()


class Dicionario(Ecra):
    nav_ativo = "Dicionário"

    def construir(self):
        self.palavras = desafios.carregar_palavras()
        self.campo = pygame.Rect(1252 - 420, 98, 420, 54)
        self.filtro_rects = []
        self.topo = 0  # primeira linha visível
        self.tabela = pygame.Rect(28, 236, 1224, 450)

    def _filtradas(self):
        hist = self.app.hist()
        q = sem_acentos(self.app.q.strip())
        out = []
        for w in self.palavras:
            if self.app.tema and self.app.tema != w["tema"]:
                continue
            desc = hist.descoberta(w["palavra"])
            if q:
                if not desc:
                    continue
                campos = [w["palavra"], w["significado"], w["plural"]]
                if not any(q in sem_acentos(t) for t in campos):
                    continue
            out.append((w, desc))
        # primeiro as descobertas, por ordem alfabética
        return sorted(out, key=lambda x: (not x[1], x[0]["palavra"] if x[1] else ""))

    def _deslocar(self, n):
        self.topo = max(0, min(self.topo + n, len(self._filtradas()) - LINHAS))

    def tratar_evento(self, ev, pos):
        if ev.type == pygame.KEYDOWN:
            passo = {pygame.K_DOWN: 1, pygame.K_UP: -1, pygame.K_PAGEDOWN: LINHAS,
                     pygame.K_PAGEUP: -LINHAS}.get(ev.key)
            if passo:
                self._deslocar(passo)
            elif ev.key == pygame.K_BACKSPACE:
                self.app.q = self.app.q[:-1]
                self.topo = 0
            elif ev.unicode and ev.unicode.isprintable():
                self.app.q += ev.unicode
                self.topo = 0
        if ev.type == pygame.MOUSEWHEEL:
            self._deslocar(-2 * ev.y)
        if ev.type == pygame.MOUSEBUTTONUP and ev.button == 1:
            for rect, cod in self.filtro_rects:
                if rect.collidepoint(pos):
                    self.app.tema = None if self.app.tema == cod else cod
                    self.topo = 0
        super().tratar_evento(ev, pos)

    def desenhar(self, surf):
        c.texto(surf, "Dicionário", (28, 120), tema.FREDOKA_BOLD, 34, tema.PRETO,
                ancora="midleft")
        vistas = sum(self.app.hist().descoberta(w["palavra"]) for w in self.palavras)
        c.texto(surf, f"{vistas} de {len(self.palavras)} descobertas", (232, 122),
                tema.NUNITO_BOLD, 20, tema.CINZA, ancora="midleft")
        # campo de pesquisa
        desenho.rect(surf, tema.BRANCO, self.campo, border_radius=27)
        desenho.rect(surf, tema.PRETO, self.campo, width=3, border_radius=27)
        lupa = recursos.icone("ic_lupa", 24, tema.PRETO)
        surf.blit(lupa, lupa.get_rect(midleft=(self.campo.x + 18, self.campo.centery)))
        texto = self.app.q or "Pesquisa"
        cor = tema.PRETO if self.app.q else tema.CINZA_CLARO
        c.texto(surf, texto, (self.campo.x + 54, self.campo.centery), tema.NUNITO_BOLD,
                20, cor, ancora="midleft")

        # filtros
        c.texto(surf, "Tema", (28, 196), tema.FREDOKA_SEMI, 22, tema.PRETO,
                ancora="midleft")
        x = 104
        self.filtro_rects = []
        for cod, nome in desafios.TEMAS.items():
            ativo = self.app.tema == cod
            larg = 46 + recursos.fonte(tema.NUNITO_XBOLD, 18).size(nome)[0] + 20
            if ativo:
                larg += 26
            rect = pygame.Rect(x, 174, larg, 44)
            desenho.rect(surf, tema.PRETO if ativo else tema.BRANCO, rect, border_radius=22)
            desenho.circle(surf, tema.BRANCO, (rect.x + 26, rect.centery), 11)
            desenho.circle(surf, CORES[cod], (rect.x + 26, rect.centery), 9)
            c.texto(surf, nome, (rect.x + 46, rect.centery), tema.NUNITO_XBOLD, 18,
                    tema.BRANCO if ativo else tema.PRETO, ancora="midleft")
            if ativo:
                xi = recursos.icone("ic_errado", 20, tema.BRANCO)
                surf.blit(xi, xi.get_rect(midright=(rect.right - 14, rect.centery)))
            self.filtro_rects.append((rect, cod))
            x += larg + 10

        self._tabela(surf)

    def _tabela(self, surf):
        t = self.tabela
        corpo = desenho.Superficie(t.size)
        desenho.rect(corpo, tema.BRANCO, corpo.get_rect(), border_radius=26)
        surf.blit(corpo, t.topleft)
        # cabeçalho
        desenho.rect(surf, tema.PRETO, (t.x, t.y, t.width, 50),
                         border_top_left_radius=26, border_top_right_radius=26)
        xs = [t.x]
        for frac, _ in COLS:
            xs.append(xs[-1] + int(t.width * frac))
        for (frac, titulo), x in zip(COLS, xs):
            c.texto(surf, titulo, (x + 24, t.y + 25), tema.NUNITO_XBOLD, 18, tema.BRANCO,
                    ancora="midleft")
        linhas = self._filtradas()
        y = t.y + 50
        if not linhas:
            c.texto(surf, "Sem resultados", (t.centerx, y + 60), tema.NUNITO_BOLD, 24,
                    tema.PRETO, ancora="center")
            return
        if len(linhas) > LINHAS:
            alt = t.height - 50 - 24
            barra = max(40, alt * LINHAS // len(linhas))
            pos = (alt - barra) * self.topo // (len(linhas) - LINHAS)
            desenho.rect(surf, tema.BEGE, (t.right - 16, y + 12, 6, alt), border_radius=3)
            desenho.rect(surf, tema.CINZA, (t.right - 16, y + 12 + pos, 6, barra),
                         border_radius=3)
        for w, desc in linhas[self.topo:self.topo + LINHAS]:
            desenho.rect(surf, tema.BEGE_LINHA, (t.x, y, t.width - 24, 2))
            cy = y + ALT_LINHA // 2
            if desc:
                c.texto(surf, w["palavra"], (xs[0] + 24, cy), tema.FREDOKA_SEMI, 24,
                        tema.PRETO, ancora="midleft")
                c.texto(surf, w["significado"], (xs[1] + 24, cy), tema.NUNITO_BOLD, 22,
                        tema.PRETO, ancora="midleft")
                c.texto(surf, w["plural"], (xs[2] + 24, cy), tema.NUNITO_BOLD, 22,
                        tema.PRETO, ancora="midleft")
            else:
                ic = recursos.icone("ic_cadeado", 24, tema.CINZA)
                surf.blit(ic, ic.get_rect(midleft=(xs[0] + 24, cy)))
                c.texto(surf, "Por descobrir", (xs[0] + 24 + 34, cy), tema.FREDOKA_MEDIO,
                        24, tema.CINZA, ancora="midleft")
            rx = xs[3] + 24
            desenho.circle(surf, CORES[w["tema"]], (rx + 9, cy), 9)
            c.texto(surf, desafios.TEMAS[w["tema"]], (rx + 28, cy), tema.NUNITO_BOLD, 20,
                    tema.PRETO, ancora="midleft")
            y += ALT_LINHA
