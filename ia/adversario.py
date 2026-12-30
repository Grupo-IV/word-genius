"""Decisões do Kandengue contra o jogador: Minimax e Expectimax.

O Kandengue tem poucas armadilhas; cada uma encarece uma ligação só para o
jogador. Sempre que o jogador chega a uma paragem, decide se usa uma agora,
e onde, ou se a guarda. É um jogo de dois adversários:

* MAX (Kandengue): guardar, ou pôr uma armadilha numa ligação à frente do jogador;
* MIN (jogador): escolher a ligação seguinte;
* valor: turnos que o jogador ainda vai gastar até à Chegada.

Sem ``modelo`` supõe que o jogador escolhe sempre o melhor (Minimax com cortes
alfa-beta). Com ``modelo``, os nós do jogador são a média pesada pela
probabilidade, aprendida, de cada escolha (Expectimax).
"""

from dataclasses import dataclass

INF = float("inf")


@dataclass
class Decisao:
    ligacao: tuple[str, str] | None  # onde põe a armadilha; None = guarda
    valor: float      # turnos que espera que o jogador ainda gaste
    base: float       # o mesmo, se nunca usasse armadilhas
    nos: int          # posições analisadas
    cortes: int       # ramos cortados pelo alfa-beta


def _alcancaveis(mapa, pos) -> list[str]:
    vistos, pilha = [], [pos]
    while pilha:
        n = pilha.pop()
        if n not in vistos:
            vistos.append(n)
            pilha += mapa.vizinhos(n)
    return vistos


def ligacoes_possiveis(mapa, pos, postas=()) -> list[tuple[str, str]]:
    """Ligações à frente do jogador onde se pode pôr uma armadilha.

    Só onde há outra saída: o jogador tem sempre um desvio.
    """
    return [(a, b) for a in _alcancaveis(mapa, pos) if len(mapa.vizinhos(a)) > 1
            for b in mapa.vizinhos(a) if (a, b) not in postas]


def decidir(mapa, pos, quantas, custo_armadilha, postas=(), modelo=None) -> Decisao:
    """``mapa`` tem os custos do jogador sem armadilhas; ``postas`` são as já usadas.

    ``modelo(pos)`` devolve {vizinho: probabilidade}.
    """
    conta = {"nos": 0, "cortes": 0}

    def rival(no, usadas, restam, alfa, beta):
        """Nó MAX. Devolve (valor, ligação escolhida)."""
        conta["nos"] += 1
        if no == mapa.chegada:
            return 0, None
        melhor, escolha = jogador(no, usadas, restam, alfa, beta), None  # guardar
        if restam:
            for lig in ligacoes_possiveis(mapa, no, usadas):
                if melhor >= beta:
                    conta["cortes"] += 1
                    break
                v = jogador(no, usadas | {lig}, restam - 1, max(alfa, melhor), beta)
                if v > melhor + 1e-9:
                    melhor, escolha = v, lig
        return melhor, escolha

    def jogador(no, usadas, restam, alfa, beta):
        """Nó MIN (ou nó de acaso, se houver modelo)."""
        conta["nos"] += 1
        saidas = {b: c + (custo_armadilha if (no, b) in usadas else 0)
                  for b, c in mapa.vizinhos(no).items()}
        if modelo is not None:
            probs = modelo(no)
            return sum(probs[b] * (c + rival(b, usadas, restam, -INF, INF)[0])
                       for b, c in saidas.items())
        pior = INF
        for b, c in sorted(saidas.items(), key=lambda s: s[1]):
            pior = min(pior, c + rival(b, usadas, restam, alfa - c, min(beta, pior) - c)[0])
            if pior <= alfa:
                conta["cortes"] += 1
                break
        return pior

    inicio = frozenset(postas)
    base = rival(pos, inicio, 0, -INF, INF)[0]
    conta.update(nos=0, cortes=0)
    valor, ligacao = rival(pos, inicio, quantas, -INF, INF)
    return Decisao(ligacao, valor, base, **conta)
