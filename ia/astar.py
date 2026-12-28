"""Procura A*: caminho do Kandengue e melhor caminho.

FASE 2: substituir os valores de exemplo pela procura A* real sobre o mapa
(estado = paragem, acção = seguir uma ligação, custo = turnos da ligação,
objectivo = K, heurística = número mínimo de ligações até K).
"""

from ia import _exemplo


def caminho_kandengue(mapa=None) -> list[str]:
    # FASE 2: calcular com A* a partir do mapa.
    return list(_exemplo.dados()["caminho_kandengue"])


def melhor_caminho(mapa=None) -> list[str]:
    # FASE 2: calcular com A* a partir do mapa.
    return list(_exemplo.dados()["melhor_caminho"])
