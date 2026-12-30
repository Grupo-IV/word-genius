"""Ponto de entrada do jogo Word Genius Angola: A Viagem das Palavras.

O jogo pensa sempre em 1280x720, mas é desenhado nos píxeis reais da janela
(ver ``ui/desenho.py``), por isso fica nítido em qualquer monitor. A imagem
mantém a proporção, com margens pretas se for preciso, e os cliques são
convertidos para as coordenadas do jogo.
"""

import os
import sys
import warnings

# O Windows não deve esticar a janela nos monitores com escala (125%, 150%...)
os.environ.setdefault("SDL_WINDOWS_DPI_AWARENESS", "permonitorv2")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")

import pygame  # noqa: E402

from jogo import config, gravacao  # noqa: E402

FORA = (-1, -1)   # rato fora do jogo


def escala_e_margem(janela):
    jw, jh = janela
    escala = min(jw / config.LARGURA, jh / config.ALTURA)
    vw, vh = round(config.LARGURA * escala), round(config.ALTURA * escala)
    return escala, (jw - vw) // 2, (jh - vh) // 2


def para_virtual(pos, escala, ox, oy):
    if escala <= 0:
        return FORA
    x, y = (pos[0] - ox) / escala, (pos[1] - oy) / escala
    return (max(0, min(config.LARGURA - 1, int(x))),
            max(0, min(config.ALTURA - 1, int(y))))


class Qualidade:
    """Escolhe a resolução de desenho.

    Em «auto» começa na resolução da janela e só baixa se o computador não
    conseguir acompanhar.
    """

    NIVEIS = (3.0, 2.0, 1.5, 1.25, 1.0, 0.75)
    LENTO_MS = 34     # tempo de desenho acima do qual a imagem perde fluidez
    AMOSTRA = 60      # fotogramas

    def __init__(self):
        self.modo = None
        self.limite = self.NIVEIS[0]
        self.tempos = []

    def escala(self, modo, janela):
        if modo != self.modo:
            self.modo, self.tempos = modo, []
            self.limite = 1.0 if modo == "leve" else self.NIVEIS[0]
        return min(janela, self.limite)

    def medir(self, ms, atual):
        if self.modo != "auto":
            return
        self.tempos.append(ms)
        if len(self.tempos) < self.AMOSTRA:
            return
        mediana = sorted(self.tempos)[self.AMOSTRA // 2]
        self.tempos = []
        if mediana > self.LENTO_MS:
            self.limite = next((n for n in self.NIVEIS if n < atual - 0.01), self.limite)


def abrir_janela(inteiro):
    lw, lh = pygame.display.get_desktop_sizes()[0]
    if inteiro:
        return pygame.display.set_mode((lw, lh), pygame.FULLSCREEN)
    k = min(lw * 0.9 / config.LARGURA, lh * 0.82 / config.ALTURA)
    janela = pygame.display.set_mode(
        (round(config.LARGURA * k), round(config.ALTURA * k)), pygame.RESIZABLE)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", DeprecationWarning)
        try:
            pygame.Window.from_display_module().minimum_size = (640, 360)
        except (AttributeError, pygame.error):
            pass
    return janela


def main(frames_smoke=0, captura=None):
    pygame.init()
    from jogo.app import App
    from ui import componentes as c
    from ui import desenho

    teste = bool(frames_smoke)
    dados = {} if teste else gravacao.ler(gravacao.caminho_predefinido())
    inteiro = App.definicoes_de(dados)["ecra_inteiro"]
    janela = abrir_janela(inteiro)
    pygame.display.set_caption(config.TITULO)
    pygame.display.set_icon(pygame.image.load(str(config.IMAGENS / "logo.png")))
    relogio = pygame.time.Clock()
    app = App(None if teste else gravacao.caminho_predefinido(), abertura=True)
    qualidade = Qualidade()
    virtual = None
    quadro = 0

    while app.a_correr:
        dt = min(0.05, relogio.tick(config.FPS) / 1000)
        if app.definicoes["ecra_inteiro"] != inteiro:
            inteiro = app.definicoes["ecra_inteiro"]
            abrir_janela(inteiro)
        janela = pygame.display.get_surface()
        escala, ox, oy = escala_e_margem(janela.get_size())
        c.definir_rato(para_virtual(pygame.mouse.get_pos(), escala, ox, oy)
                       if pygame.mouse.get_focused() else FORA)

        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                app.sair()
            elif ev.type == pygame.KEYDOWN and ev.key == pygame.K_F11:
                app.alternar("ecra_inteiro")
            elif ev.type == pygame.KEYDOWN and ev.key == pygame.K_ESCAPE:
                app.escape()
            else:
                pos = getattr(ev, "pos", None) or pygame.mouse.get_pos()
                app.tratar_evento(ev, para_virtual(pos, escala, ox, oy))

        app.actualizar(dt)
        if not pygame.display.get_active() and not teste:
            continue  # minimizada: não gasta processador a desenhar

        e = qualidade.escala(app.definicoes["qualidade"], escala)
        desenho.definir_escala(e)
        tamanho = (desenho.px(config.LARGURA), desenho.px(config.ALTURA))
        if virtual is None or virtual.fis.get_size() != tamanho:
            virtual = desenho.Superficie((config.LARGURA, config.ALTURA), opaca=True)
        app.desenhar(virtual)

        final = (round(config.LARGURA * escala), round(config.ALTURA * escala))
        if (ox, oy) != (0, 0):
            janela.fill((0, 0, 0))
        if final == tamanho:
            janela.blit(virtual.fis, (ox, oy))
        elif min(final) > 0:
            janela.blit(pygame.transform.smoothscale(virtual.fis, final), (ox, oy))
        pygame.display.flip()
        qualidade.medir(relogio.get_rawtime(), e)

        quadro += 1
        if captura and quadro == max(2, frames_smoke - 1):
            pygame.image.save(virtual.fis, captura)
        if frames_smoke and quadro >= frames_smoke:
            app.sair()

    pygame.quit()


if __name__ == "__main__":
    smoke = 0
    cap = None
    if "--smoke" in sys.argv:
        i = sys.argv.index("--smoke")
        smoke = int(sys.argv[i + 1]) if i + 1 < len(sys.argv) else 30
    if "--captura" in sys.argv:
        i = sys.argv.index("--captura")
        cap = sys.argv[i + 1]
        smoke = smoke or 3
    main(frames_smoke=smoke, captura=cap)
    sys.exit(0)
