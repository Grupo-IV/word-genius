"""Procura A*: caminho do Kandengue e melhor caminho.

Estado = paragem actual; acção = seguir uma ligação; custo = turnos da
ligação; objectivo = Chegada. A heurística é o número mínimo de ligações até
à Chegada: como cada ligação custa pelo menos 1 turno, nunca exagera o custo
e a solução encontrada é óptima.

A avaliação é f(n) = g(n) + peso × h(n). Com peso 1 é o A* normal; com 0 ignora
a heurística (custo uniforme); acima de 1 analisa menos paragens, mas pode
exagerar o custo e deixar de encontrar o melhor caminho.
"""

import heapq
from collections import deque


def heuristica(mapa) -> dict[str, int]:
    """h(n): número mínimo de ligações de cada paragem até à Chegada."""
    inverso: dict[str, list[str]] = {}
    for a in mapa.paragens:
        for b in mapa.vizinhos(a):
            inverso.setdefault(b, []).append(a)
    h = {mapa.chegada: 0}
    fila = deque([mapa.chegada])
    while fila:
        n = fila.popleft()
        for anterior in inverso.get(n, []):
            if anterior not in h:
                h[anterior] = h[n] + 1
                fila.append(anterior)
    return h


def procurar(mapa, origem=None, peso=1) -> tuple[list[str], int, int]:
    """Devolve (caminho, custo, paragens expandidas); caminho vazio se não houver."""
    if peso < 0:
        raise ValueError("o peso da heurística não pode ser negativo")
    origem = origem or mapa.partida
    h = heuristica(mapa)
    if origem not in h:
        return [], 0, 0
    fronteira = [(peso * h[origem], origem)]
    melhor_g = {origem: 0}
    veio_de: dict[str, str] = {}
    fechados = set()
    while fronteira:
        _, atual = heapq.heappop(fronteira)
        if atual in fechados:
            continue
        fechados.add(atual)
        if atual == mapa.chegada:
            caminho = [atual]
            while caminho[-1] in veio_de:
                caminho.append(veio_de[caminho[-1]])
            return caminho[::-1], melhor_g[atual], len(fechados)
        for viz, custo in mapa.vizinhos(atual).items():
            g = melhor_g[atual] + custo
            if viz in h and g < melhor_g.get(viz, float("inf")):
                melhor_g[viz] = g
                veio_de[viz] = atual
                heapq.heappush(fronteira, (g + peso * h[viz], viz))
    return [], 0, len(fechados)


def melhor_caminho(mapa) -> list[str]:
    return procurar(mapa)[0]


def custo_melhor(mapa) -> int:
    return procurar(mapa)[1]
