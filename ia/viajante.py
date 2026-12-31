"""O Viajante: agente que joga no lugar do jogador, no modo demonstração.

Percebe as estradas como o jogador as vê (chuva e armadilhas) e volta a
planear com A* em cada paragem. As respostas aos desafios são simuladas:
falha cada tentativa com probabilidade ``erro``, até acertar.
"""

import random
from dataclasses import dataclass

from ia import astar


@dataclass
class Plano:
    destino: str        # paragem seguinte
    falta: int          # turnos que espera gastar até à Chegada
    expandidas: int     # paragens analisadas


class Viajante:
    def __init__(self, erro: float, sorte=random):
        self.erro, self.sorte = erro, sorte

    def decidir(self, mapa, pos) -> Plano:
        caminho, custo, expandidas = astar.procurar(mapa, pos)
        return Plano(caminho[1], custo, expandidas)

    def responder(self) -> int:
        """Quantas vezes falha antes de acertar."""
        falhas = 0
        while self.sorte.random() < self.erro:
            falhas += 1
        return falhas
