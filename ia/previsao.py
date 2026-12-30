"""Previsão probabilística: «o jogo prevê que podes errar».

Probabilidade de errar uma palavra = (erros + 1) / (respostas + 2). É uma
estimativa bayesiana: começa em 50% e ajusta-se a cada resposta.
"""


def probabilidade_erro(historico, palavra: str) -> float:
    v = historico.palavras.get(palavra, {"ok": 0, "mal": 0})
    return (v["mal"] + 1) / (v["ok"] + v["mal"] + 2)


def probabilidades(historico, quantas: int = 2) -> list[dict]:
    """As palavras já respondidas com maior probabilidade de erro."""
    itens = [{"palavra": p, "valor": round(100 * probabilidade_erro(historico, p))}
             for p, v in historico.palavras.items() if v["ok"] + v["mal"] > 0]
    itens.sort(key=lambda i: -i["valor"])
    return itens[:quantas]
