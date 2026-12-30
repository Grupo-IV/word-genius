"""Aprender com o jogador.

* Modelo de escolhas: conta que caminho o jogador escolheu em cada paragem, em
  todas as viagens, e estima P(b | a) = (n(a, b) + 1) / (n(a) + saídas de a).
  Sem dados, todas as saídas são igualmente prováveis (suavização de Laplace).
* Ajuda: a quem erra muito, o Kandengue dá mais avanço.
"""

RESPOSTAS_MINIMAS = 6   # antes disto há poucos dados para ajustar
TAXA_ALTA = 0.4


def probabilidades_escolha(escolhas: dict[str, int], mapa, a: str) -> dict[str, float]:
    saidas = list(mapa.vizinhos(a))
    total = sum(escolhas.get(a + b, 0) for b in saidas) + len(saidas)
    return {b: (escolhas.get(a + b, 0) + 1) / total for b in saidas}


def taxa_erro(historico) -> float:
    """Probabilidade estimada de o jogador errar a próxima resposta."""
    ok = sum(v["ok"] for v in historico.palavras.values())
    mal = sum(v["mal"] for v in historico.palavras.values())
    return (mal + 1) / (ok + mal + 2)


def ajuste_avanco(historico) -> int:
    """Turnos de avanço extra para quem está com dificuldade."""
    respostas = sum(v["ok"] + v["mal"] for v in historico.palavras.values())
    return int(respostas >= RESPOSTAS_MINIMAS and taxa_erro(historico) > TAXA_ALTA)
