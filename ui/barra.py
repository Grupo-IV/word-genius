"""Barra superior: a faixa decorativa e o cabeçalho com logótipo, navegação,
turnos, pontos e o botão de definições. É igual em todos os ecrãs."""

import pygame

from jogo import config
from ui import componentes as c
from ui import recursos, tema

FAIXA_ALTURA = 14
CABECALHO_ALTURA = 72
ALTURA = FAIXA_ALTURA + CABECALHO_ALTURA  # 86

_faixa_surf: pygame.Surface | None = None

NAV = ["Início", "Mapa", "Dicionário", "Progresso"]


def _faixa() -> pygame.Surface:
    global _faixa_surf
    if _faixa_surf is None:
        s = pygame.Surface((config.LARGURA, FAIXA_ALTURA))
        s.fill(tema.PRETO)
        for x in range(0, config.LARGURA, 80):
            pygame.draw.polygon(s, tema.DOURADO, [(x, 14), (x + 10, 2), (x + 20, 14)])
            pygame.draw.polygon(s, tema.CREME, [(x + 20, 2), (x + 40, 2), (x + 30, 13)])
            pygame.draw.polygon(s, tema.VERMELHO, [(x + 40, 14), (x + 50, 2), (x + 60, 14)])
            pygame.draw.polygon(s, tema.CREME, [(x + 60, 2), (x + 80, 2), (x + 70, 13)])
        _faixa_surf = s
    return _faixa_surf


class Barra:
    def __init__(self, callbacks: dict):
        self.cb = callbacks
        self.botoes_nav: dict[str, c.Botao] = {}
        y = FAIXA_ALTURA + (CABECALHO_ALTURA - 54) // 2  # 23
        x = 0  # colocado em preparar()
        for rotulo in NAV:
            larg = recursos.fonte(tema.NUNITO_XBOLD, 17).size(rotulo)[0] + 34
            self.botoes_nav[rotulo] = c.Botao(
                (x, y + 5, larg, 44), rotulo, raio=22,
                ficheiro=tema.NUNITO_XBOLD, tamanho=17, nome=f"nav:{rotulo}")
        # botão de definições (círculo)
        self.btn_def = c.Botao(
            (1280 - 28 - 48, 14 + (72 - 48) // 2, 48, 48), "",
            ao_clicar=callbacks.get("definicoes"), raio=24,
            fundo=tema.BRANCO, icone="ic_definicoes", cor_icone=tema.PRETO,
            tam_icone=26, nome="definicoes")
        self._posicionar_nav()

    def _posicionar_nav(self):
        larguras = [b.rect.width for b in self.botoes_nav.values()]
        total = sum(larguras) + 2 * (len(larguras) - 1) + 10  # +padding 5 de cada lado
        x = config.LARGURA // 2 - total // 2 + 5
        for b in self.botoes_nav.values():
            b.rect.x = x
            x += b.rect.width + 2

    def actualizar(self, ativo: str, mapa_ok: bool):
        callmap = {
            "Início": self.cb.get("inicio"),
            "Mapa": self.cb.get("mapa"),
            "Dicionário": self.cb.get("dicionario"),
            "Progresso": self.cb.get("progresso"),
        }
        for rotulo, b in self.botoes_nav.items():
            b.ao_clicar = callmap[rotulo]
            activo = rotulo == ativo
            b.fundo = tema.DOURADO if activo else None
            b.cor_texto = tema.PRETO if activo else tema.BRANCO
            b.inativo = (rotulo == "Mapa" and not mapa_ok)
            b.estilo_inativo = "opaco"

    def botoes(self) -> list[c.Botao]:
        return [*self.botoes_nav.values(), self.btn_def]

    def tratar_evento(self, ev, pos) -> bool:
        tratado = False
        for b in self.botoes():
            if b.clicado(ev, pos):
                tratado = True
        return tratado

    def desenhar(self, surf, ativo: str, tem_jogo: bool, turnos: int, pontos: int,
                 mapa_ok: bool = False):
        self.actualizar(ativo, mapa_ok)
        surf.blit(_faixa(), (0, 0))

        # logótipo + título
        logo = recursos.imagem("logo.png")
        logo = pygame.transform.smoothscale(logo, (50, 50))
        surf.blit(logo, (28, 14 + (72 - 50) // 2))
        c.texto(surf, "Word Genius Angola", (90, 14 + 36),
                tema.FREDOKA_SEMI, 21, tema.PRETO, ancora="midleft")

        # contentor preto da navegação
        primeiro = next(iter(self.botoes_nav.values()))
        ultimo = list(self.botoes_nav.values())[-1]
        cont = pygame.Rect(primeiro.rect.left - 5, 14 + (72 - 54) // 2,
                           ultimo.rect.right - primeiro.rect.left + 10, 54)
        pygame.draw.rect(surf, tema.PRETO, cont, border_radius=28)
        for b in self.botoes_nav.values():
            b.desenhar(surf)

        # chips de turnos e pontos (só com jogo a decorrer)
        direita = 1280 - 28 - 48 - 8
        if tem_jogo:
            direita = self._chip(surf, direita, 50, "ic_estrela_fake", pontos, "Pontos",
                                 usar_estrela=True) - 8
            self._chip(surf, direita, 50, "ic_relogio", turnos, "Turnos")
        self.btn_def.desenhar(surf)

    def _chip(self, surf, direita, cy, icone, valor, rotulo, *, usar_estrela=False):
        img_rot = recursos.fonte(tema.NUNITO_BOLD, 17).render(rotulo, True, tema.PRETO)
        img_val = recursos.fonte(tema.FREDOKA_BOLD, 22).render(str(valor), True, tema.PRETO)
        larg = 16 + 22 + 8 + img_rot.get_width() + 8 + img_val.get_width() + 16
        rect = pygame.Rect(direita - larg, cy - 24, larg, 48)
        pygame.draw.rect(surf, tema.BRANCO, rect, border_radius=24)
        x = rect.left + 16
        if usar_estrela:
            ic = pygame.transform.smoothscale(recursos.imagem("estrela.png"), (22, 22))
        else:
            ic = recursos.icone(icone, 22, tema.PRETO)
        surf.blit(ic, ic.get_rect(midleft=(x, cy)))
        x += 22 + 8
        surf.blit(img_rot, img_rot.get_rect(midleft=(x, cy)))
        x += img_rot.get_width() + 8
        surf.blit(img_val, img_val.get_rect(midleft=(x, cy)))
        return rect.left
