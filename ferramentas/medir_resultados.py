"""Gera as tabelas de resultados do relatório com o código do próprio jogo.

    .venv\\Scripts\\python.exe -m ferramentas.medir_resultados

1. Pesquisa de Luanda a Malanje: largura, custo uniforme e A*.
2. Decisão da armadilha: posições analisadas com e sem cortes alfa-beta.
3. Dificuldade: percentagem de vitórias por nível, com viagens simuladas.

A mesma semente dá sempre os mesmos números (na mesma versão do Python).
"""

import argparse
import heapq
import random
from concurrent.futures import ProcessPoolExecutor

from ia import adversario, astar
from jogo import config
from jogo.partida import Partida, carregar_mapa

SEMENTE = 2026
VIAGENS = 500
ERROS = (0, 0.15, 0.30)


# -- 1. pesquisa ------------------------------------------------------------
def procura_simples(mapa, prioridade):
    """Procura sem heurística; ``prioridade(custo, ligações)`` ordena a fronteira."""
    fronteira, fechados = [(0, 0, 0, mapa.partida)], set()
    entradas = 0
    while fronteira:
        _, _, custo, no = heapq.heappop(fronteira)
        if no in fechados:
            continue
        fechados.add(no)
        if no == mapa.chegada:
            return custo, len(fechados)
        ligacoes = _profundidade(mapa, no) + 1
        for viz, c in mapa.vizinhos(no).items():
            entradas += 1
            heapq.heappush(fronteira, (prioridade(custo + c, ligacoes), entradas, custo + c, viz))
    return None, len(fechados)


def _profundidade(mapa, destino) -> int:
    """Número mínimo de ligações da partida até ``destino``."""
    camada, n = {mapa.partida}, 0
    while destino not in camada:
        camada, n = {v for no in camada for v in mapa.vizinhos(no)}, n + 1
    return n


def tabela_pesquisa(mapa) -> list[tuple]:
    return [("Largura", *procura_simples(mapa, lambda custo, ligacoes: ligacoes)),
            ("Custo uniforme", *procura_simples(mapa, lambda custo, ligacoes: custo)),
            ("A*", *astar.procurar(mapa)[1:])]


# -- 2. cortes alfa-beta ----------------------------------------------------
def minimax_sem_cortes(mapa, pos, restam, custo, postas=frozenset()):
    """(valor, posições analisadas) da mesma árvore de ``adversario.decidir``, inteira."""
    nos = 1
    if pos == mapa.chegada:
        return 0, nos

    def mover(usadas, r):
        nonlocal nos
        nos += 1
        valores = []
        for b, c in mapa.vizinhos(pos).items():
            v, n = minimax_sem_cortes(mapa, b, r, custo, usadas)
            nos += n
            valores.append(v + c + (custo if (pos, b) in usadas else 0))
        return min(valores)
    melhor = mover(postas, restam)
    if restam:
        for lig in adversario.ligacoes_possiveis(mapa, pos, postas):
            melhor = max(melhor, mover(postas | {lig}, restam - 1))
    return melhor, nos


def tabela_cortes(mapa) -> list[tuple]:
    linhas = []
    for quantas in (1, 2):
        valor, nos = minimax_sem_cortes(mapa, mapa.partida, quantas, config.ARMADILHA_CUSTA)
        d = adversario.decidir(mapa, mapa.partida, quantas, config.ARMADILHA_CUSTA)
        if d.valor != valor:
            raise AssertionError("os cortes mudaram o valor da decisão")
        linhas.append((quantas, nos, d.nos))
    return linhas


# -- 3. dificuldade ---------------------------------------------------------
def viagem(mapa, nivel, erro) -> bool:
    """O jogador segue o melhor caminho do momento e falha cada tentativa com
    probabilidade ``erro``, até acertar. Começa sem histórico."""
    p = Partida(mapa, nivel=nivel)
    while not p.chegou():
        p.avancar(astar.procurar(p.mapa_jogador(), p.pos)[0][1])
        tentativas = 0
        while random.random() < erro:
            p.errar([])
            tentativas += 1
        p.acertar([], tentativas, 0)
        p.contar_embalo(tentativas)
    p.terminar()
    return p.ganhou


def taxa_vitorias(caso) -> float:
    nivel, erro, viagens, semente = caso
    random.seed(f"{semente}/{nivel}/{erro}")  # cada caso tem a sua sequência
    mapa = carregar_mapa()
    return sum(viagem(mapa, nivel, erro) for _ in range(viagens)) / viagens


def tabela_dificuldade(viagens=VIAGENS, semente=SEMENTE) -> dict[tuple, float]:
    casos = [(n, e, viagens, semente) for e in ERROS for n in config.NIVEIS]
    with ProcessPoolExecutor(3) as grupo:
        return {caso[:2]: taxa for caso, taxa in zip(casos, grupo.map(taxa_vitorias, casos))}


def main():
    args = argparse.ArgumentParser(description="Gera as tabelas de resultados do relatório.")
    args.add_argument("--viagens", type=int, default=VIAGENS, help="viagens por caso")
    args.add_argument("--semente", type=int, default=SEMENTE)
    a = args.parse_args()
    mapa = carregar_mapa()

    print("Pesquisa de Luanda a Malanje, sem chuva\n")
    print("| Procura | Custo | Paragens analisadas |\n|---|---|---|")
    for nome, custo, exp in tabela_pesquisa(mapa):
        print(f"| {nome} | {custo} | {exp} |")

    print("\nDecisão a partir de Luanda, sem chuva\n")
    print("| Armadilhas | Posições sem cortes | Com alfa-beta | Redução |\n|---|---|---|---|")
    for quantas, sem, com in tabela_cortes(mapa):
        print(f"| {quantas} | {sem} | {com} | {1 - com / sem:.0%} |")

    print(f"\nVitórias em {a.viagens} viagens por caso, semente {a.semente}\n")
    taxas = tabela_dificuldade(a.viagens, a.semente)
    print("| Probabilidade de falhar cada tentativa | Nível 1 | Nível 2 | Nível 3 |\n|---|---|---|---|")
    for e in ERROS:
        print(f"| {e:.0%} | " + " | ".join(f"{taxas[n, e]:.0%}" for n in config.NIVEIS) + " |")


if __name__ == "__main__":
    main()
