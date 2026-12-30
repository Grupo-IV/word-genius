"""Componentes reutilizáveis: texto, botões e gestão de foco."""

import pygame

from ui import desenho, recursos, tema

AO_CLICAR = None  # chamada em cada clique num botão (som)

# Posição do rato em coordenadas virtuais (1280x720), actualizada pelo main.
RATO = (0, 0)


def definir_rato(pos: tuple[int, int]) -> None:
    global RATO
    RATO = pos


def escurecer(cor: tuple[int, int, int], fator: float) -> tuple[int, int, int]:
    return tuple(max(0, min(255, round(c * fator))) for c in cor[:3])


# ---------------------------------------------------------------------------
# Texto
# ---------------------------------------------------------------------------
def texto(surf, s, pos, ficheiro, tamanho, cor, *, ancora="topleft"):
    img = recursos.texto(ficheiro, tamanho, str(s), tuple(cor))
    rect = img.get_rect(**{ancora: pos})
    surf.blit(img, rect)
    return rect


def tamanho_que_cabe(s, ficheiro: str, tamanho: int, largura_max: int) -> int:
    """O maior tamanho de letra, até ``tamanho``, em que o texto cabe numa linha."""
    larg = recursos.fonte(ficheiro, tamanho).size(str(s))[0]
    return tamanho if larg <= largura_max else int(tamanho * largura_max / larg)


def quebrar(s: str, ficheiro: str, tamanho: int, largura_max: int) -> list[str]:
    fonte = recursos.fonte(ficheiro, tamanho)
    linhas, atual = [], ""
    for palavra in s.split(" "):
        tentativa = f"{atual} {palavra}".strip()
        if fonte.size(tentativa)[0] <= largura_max or not atual:
            atual = tentativa
        else:
            linhas.append(atual)
            atual = palavra
    if atual:
        linhas.append(atual)
    return linhas


def texto_multilinha(surf, s, pos, ficheiro, tamanho, cor, largura_max,
                     *, entrelinha=1.3, centrado=False):
    altura = int(tamanho * entrelinha)
    x, y = pos
    for linha in quebrar(s, ficheiro, tamanho, largura_max):
        img = recursos.texto(ficheiro, tamanho, linha, tuple(cor))
        rect = img.get_rect(midtop=(x, y)) if centrado else img.get_rect(topleft=(x, y))
        surf.blit(img, rect)
        y += altura
    return y


# ---------------------------------------------------------------------------
# Botão com estados: normal, rato por cima, premido, com foco e inactivo
# ---------------------------------------------------------------------------
class Botao:
    def __init__(self, rect, rotulo="", ao_clicar=None, *,
                 fundo=tema.VERMELHO, cor_texto=tema.BRANCO,
                 ficheiro=tema.FREDOKA_SEMI, tamanho=23,
                 borda=None, esp_borda=0, raio=32,
                 icone=None, cor_icone=None, tam_icone=24,
                 inativo=False, estilo_inativo="bt", nome=""):
        self.rect = pygame.Rect(rect)
        self.rotulo = rotulo
        self.ao_clicar = ao_clicar
        self.fundo = fundo
        self.cor_texto = cor_texto
        self.ficheiro = ficheiro
        self.tamanho = tamanho
        self.borda = borda
        self.esp_borda = esp_borda
        self.raio = raio
        self.icone = icone
        self.cor_icone = cor_icone or cor_texto
        self.tam_icone = tam_icone
        self.inativo = inativo
        self.estilo_inativo = estilo_inativo
        self.nome = nome
        self.focado = False
        self._premido = False

    # -- estado --
    def _sob_rato(self):
        return self.rect.collidepoint(RATO)

    # -- eventos --
    def clicado(self, ev, pos) -> bool:
        if self.inativo:
            return False
        if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1 and self.rect.collidepoint(pos):
            self._premido = True
        elif ev.type == pygame.MOUSEBUTTONUP and ev.button == 1:
            premido = self._premido
            self._premido = False
            if premido and self.rect.collidepoint(pos):
                self.activar()
                return True
        return False

    def activar(self):
        if not self.inativo and self.ao_clicar:
            if AO_CLICAR:
                AO_CLICAR()
            self.ao_clicar()

    # -- desenho --
    def desenhar(self, surf):
        fundo, cor_texto, borda = self.fundo, self.cor_texto, self.borda
        esp = self.esp_borda

        if self.inativo:
            if self.estilo_inativo == "bt":
                fundo = tema.BEGE_BOTAO
                cor_texto = tema.BEGE_TEXTO
                borda = tema.CINZA_BORDA if self.esp_borda else None
            elif self.estilo_inativo == "opaco":
                pass
        elif fundo is not None and self._premido and self._sob_rato():
            fundo = escurecer(fundo, 0.88)
        elif fundo is not None and self._sob_rato():
            fundo = escurecer(fundo, 0.94)

        if fundo is not None:
            desenho.rect(surf, fundo, self.rect, border_radius=self.raio)
        if borda is not None and esp:
            desenho.rect(surf, borda, self.rect, width=esp, border_radius=self.raio)

        self._desenhar_conteudo(surf, cor_texto)

        if self.inativo and self.estilo_inativo == "dim":
            veu = desenho.Superficie(self.rect.size)
            veu.fill((*tema.FUNDO, 140))
            surf.blit(veu, self.rect.topleft)

        if self.focado and not self.inativo:
            anel = self.rect.inflate(8, 8)
            desenho.rect(surf, tema.FOCO, anel, width=4,
                             border_radius=self.raio + 4)

    def _desenhar_conteudo(self, surf, cor_texto):
        img_texto = None
        if self.rotulo:
            img_texto = recursos.texto(self.ficheiro, self.tamanho, self.rotulo,
                                       tuple(cor_texto))
        img_icone = None
        if self.icone:
            cor = tema.BEGE_TEXTO if (self.inativo and self.estilo_inativo == "bt") else self.cor_icone
            img_icone = recursos.icone(self.icone, self.tam_icone, cor)

        gap = 12 if (img_texto and img_icone) else 0
        larg = (img_icone.get_width() if img_icone else 0) + gap + \
               (img_texto.get_width() if img_texto else 0)
        x = self.rect.centerx - larg // 2
        if img_icone:
            surf.blit(img_icone, img_icone.get_rect(midleft=(x, self.rect.centery)))
            x += img_icone.get_width() + gap
        if img_texto:
            surf.blit(img_texto, img_texto.get_rect(midleft=(x, self.rect.centery)))


class GestorFoco:
    """Permite navegar pelos botões com Tab e activar com Enter/Espaço."""

    def __init__(self, botoes=None):
        self.botoes = list(botoes or [])
        self.indice = -1

    def definir(self, botoes):
        self.botoes = list(botoes)
        self.indice = -1
        self._actualizar()

    def _actualizar(self):
        for i, b in enumerate(self.botoes):
            b.focado = (i == self.indice)

    def tratar_evento(self, ev) -> bool:
        if ev.type != pygame.KEYDOWN:
            return False
        ativos = [b for b in self.botoes if not b.inativo]
        if ev.key == pygame.K_TAB:
            if not ativos:
                return True
            passo = -1 if (ev.mod & pygame.KMOD_SHIFT) else 1
            # avança na lista completa, saltando inactivos
            n = len(self.botoes)
            if self.indice < 0:
                self.indice = 0 if passo > 0 else n - 1
            else:
                self.indice = (self.indice + passo) % n
            voltas = 0
            while self.botoes[self.indice].inativo and voltas < n:
                self.indice = (self.indice + passo) % n
                voltas += 1
            self._actualizar()
            return True
        if ev.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
            if 0 <= self.indice < len(self.botoes):
                self.botoes[self.indice].activar()
                return True
        return False
