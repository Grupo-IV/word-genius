"""Gera pesos estáticos (.ttf) a partir das fontes variáveis Fredoka e Nunito.

Uso:
    python ferramentas/instanciar_fontes.py <Fredoka.ttf> <Nunito.ttf> <destino>

As fontes variáveis são descarregadas do repositório google/fonts. Este
passo corre só quando é preciso gerar outra vez os ficheiros de letra; não
faz parte do jogo.
"""

import sys
from pathlib import Path

from fontTools import ttLib
from fontTools.varLib.instancer import instantiateVariableFont


def instancia(origem: Path, destino: Path, eixos: dict) -> None:
    fonte = ttLib.TTFont(str(origem))
    instantiateVariableFont(fonte, eixos, inplace=True)
    fonte.save(str(destino))
    print("  ->", destino.name, eixos)


def main() -> None:
    fredoka = Path(sys.argv[1])
    nunito = Path(sys.argv[2])
    destino = Path(sys.argv[3])
    destino.mkdir(parents=True, exist_ok=True)

    print("Fredoka:")
    instancia(fredoka, destino / "Fredoka-Medium.ttf", {"wght": 500, "wdth": 100})
    instancia(fredoka, destino / "Fredoka-SemiBold.ttf", {"wght": 600, "wdth": 100})
    instancia(fredoka, destino / "Fredoka-Bold.ttf", {"wght": 700, "wdth": 100})

    print("Nunito:")
    instancia(nunito, destino / "Nunito-Medium.ttf", {"wght": 500})
    instancia(nunito, destino / "Nunito-Bold.ttf", {"wght": 700})
    instancia(nunito, destino / "Nunito-ExtraBold.ttf", {"wght": 800})


if __name__ == "__main__":
    main()
