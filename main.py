"""Ponto de entrada do jogo Word Genius Angola: A Viagem das Palavras.

O jogo é sempre desenhado numa superfície fixa de 1280x720. A janela pode
ser redimensionada: a imagem é escalada sem deformar (com margens pretas) e
os cliques são convertidos para as coordenadas fixas, para acertarem no
sítio certo em qualquer tamanho.
"""

import sys

import pygame

from jogo import config


def escala_e_margem(janela):
    jw, jh = janela
    escala = min(jw / config.LARGURA, jh / config.ALTURA)
    vw, vh = config.LARGURA * escala, config.ALTURA * escala
    return escala, int((jw - vw) / 2), int((jh - vh) / 2)


def para_virtual(pos, escala, ox, oy):
    x = (pos[0] - ox) / escala if escala else 0
    y = (pos[1] - oy) / escala if escala else 0
    return (max(0, min(config.LARGURA - 1, int(x))),
            max(0, min(config.ALTURA - 1, int(y))))


def main(frames_smoke=0, captura=None):
    pygame.init()
    janela = pygame.display.set_mode((config.LARGURA, config.ALTURA), pygame.RESIZABLE)
    pygame.display.set_caption(config.TITULO)
    relogio = pygame.time.Clock()
    virtual = pygame.Surface((config.LARGURA, config.ALTURA))

    from jogo.app import App
    from ui import componentes as c
    app = App()

    a_correr = True
    quadro = 0
    while a_correr:
        escala, ox, oy = escala_e_margem(janela.get_size())
        c.definir_rato(para_virtual(pygame.mouse.get_pos(), escala, ox, oy))

        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                a_correr = False
            elif ev.type == pygame.VIDEORESIZE:
                janela = pygame.display.set_mode((ev.w, ev.h), pygame.RESIZABLE)
            elif ev.type == pygame.KEYDOWN and ev.key == pygame.K_ESCAPE:
                if app.modal is not None:
                    app.fechar_modal()
                else:
                    app.abrir_pausa()
            else:
                pos = para_virtual(getattr(ev, "pos", pygame.mouse.get_pos()),
                                   escala, ox, oy)
                app.tratar_evento(ev, pos)

        app.desenhar(virtual)

        janela.fill((0, 0, 0))
        esc = pygame.transform.smoothscale(
            virtual, (int(config.LARGURA * escala), int(config.ALTURA * escala)))
        janela.blit(esc, (ox, oy))
        pygame.display.flip()
        relogio.tick(config.FPS)

        quadro += 1
        if captura and quadro == 2:
            pygame.image.save(virtual, captura)
        if frames_smoke and quadro >= frames_smoke:
            a_correr = False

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
