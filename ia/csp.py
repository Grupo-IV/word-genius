"""Satisfação de restrições (CSP): grelha das palavras cruzadas.

FASE 2: substituir a grelha de exemplo pela resolução por retrocesso (MRV +
verificação antecipada), com as palavras do dicionário como domínios.
"""

from ia import _exemplo


def grelha_cruzadas() -> dict:
    # FASE 2: resolver a grelha com um solucionador de restrições.
    return _exemplo.dados()["cruzadas"]
