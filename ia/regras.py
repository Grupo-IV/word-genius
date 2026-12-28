"""Sistema de regras: plural das palavras e explicação do Kota.

FASE 2: substituir por regras avaliadas por ordem (prefixo + tipo da
palavra) que produzem o plural e a explicação da regra usada.
"""

from ia import _exemplo
from jogo import desafios


def plural(palavra: str, tipo: str | None = None) -> tuple[str, str]:
    # FASE 2: aplicar as regras do Kota (mu-/a-, mu-/mi-, ki-/i-, ...).
    info = desafios.PALAVRAS.get(palavra, {})
    pl = info.get("plural", "—")
    explicacao = (f"«{palavra}» começa por mu- e é uma pessoa. "
                  "As pessoas trocam mu- por a-.") if palavra == "mutu" else ""
    return pl, explicacao


def dica(palavra: str) -> str:
    _ = _exemplo.dados()  # mantém a ligação ao formato de exemplo
    return "mutu é uma pessoa ou uma coisa?"
