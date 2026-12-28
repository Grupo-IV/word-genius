"""Ponto de entrada do jogo Word Genius Angola: A Viagem das Palavras.

Nesta etapa abre apenas a janela com o fundo do jogo. Os ecrãs e a lógica
são acrescentados nas etapas seguintes.
"""

import sys

import pygame

from jogo import config

FUNDO = (243, 236, 223)  # #F3ECDF (passa para ui/tema.py na etapa da UI)


def main(frames_smoke: int = 0) -> None:
    pygame.init()
    ecra = pygame.display.set_mode((config.LARGURA, config.ALTURA), pygame.RESIZABLE)
    pygame.display.set_caption(config.TITULO)
    relogio = pygame.time.Clock()

    a_correr = True
    quadro = 0
    while a_correr:
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                a_correr = False
            elif ev.type == pygame.KEYDOWN and ev.key == pygame.K_ESCAPE:
                a_correr = False

        ecra.fill(FUNDO)
        pygame.display.flip()
        relogio.tick(config.FPS)

        quadro += 1
        if frames_smoke and quadro >= frames_smoke:
            a_correr = False

    pygame.quit()


if __name__ == "__main__":
    smoke = 0
    if "--smoke" in sys.argv:
        i = sys.argv.index("--smoke")
        smoke = int(sys.argv[i + 1]) if i + 1 < len(sys.argv) else 30
    main(frames_smoke=smoke)
    sys.exit(0)


if __name__ == "__main__":
    main()
