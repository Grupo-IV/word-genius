"""Previsão probabilística: «o jogo prevê que podes errar».

FASE 2: substituir os valores de exemplo pela estimativa bayesiana
(erros + 1) / (respostas + 2) sobre o histórico de cada jogador.
"""

from ia import _exemplo


def probabilidades(historico=None) -> list[dict]:
    # FASE 2: calcular a partir do histórico do jogador.
    return list(_exemplo.dados()["previsao"])
