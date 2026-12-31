"""Treina e avalia o modelo que prevê o caminho do jogador.

    .venv\\Scripts\\python.exe -m ferramentas.avaliar_aprendizagem

Cada jogador simulado tem um hábito: em cada paragem com mais de uma saída há
uma preferida, que escolhe 80% das vezes. O modelo aprende com N viagens e é
avaliado em viagens novas do mesmo jogador, que não entraram no treino:

* acerto: vezes em que a saída mais provável para o modelo foi a escolhida;
* perda: média de -ln(probabilidade dada à saída escolhida); quanto menor, melhor;
* armadilhas: turnos que custam ao jogador, por viagem no nível 3, com o
  Kandengue a usar o que aprendeu (Expectimax) e sem o usar (Minimax).

O jogador simulado segue sempre o hábito, mesmo quando vê uma armadilha.
"""

import argparse
import math
import random
from concurrent.futures import ProcessPoolExecutor

from ia import aprendizagem
from jogo import config
from jogo.partida import Partida, carregar_mapa

SEMENTE = 2026
JOGADORES = 120
TREINOS = (0, 1, 3, 9, 30)
VIAGENS_TESTE = 50     # para medir a previsão
VIAGENS_CORRIDA = 4    # para medir as armadilhas (mais lentas de simular)
HABITO = 0.8


class Jogador:
    def __init__(self, mapa, sorte):
        self.mapa, self.sorte = mapa, sorte
        self.preferida = {a: sorte.choice(list(mapa.vizinhos(a)))
                          for a in mapa.paragens if mapa.vizinhos(a)}

    def escolher(self, a) -> str:
        outras = [b for b in self.mapa.vizinhos(a) if b != self.preferida[a]]
        if not outras or self.sorte.random() < HABITO:
            return self.preferida[a]
        return self.sorte.choice(outras)

    def viagem(self) -> list[tuple[str, str]]:
        a, feitas = self.mapa.partida, []
        while a != self.mapa.chegada:
            b = self.escolher(a)
            feitas.append((a, b))
            a = b
        return feitas


def treinar(viagens) -> dict[str, int]:
    """As contagens que o jogo guarda no histórico do jogador."""
    escolhas = {}
    for a, b in (lig for v in viagens for lig in v):
        escolhas[a + b] = escolhas.get(a + b, 0) + 1
    return escolhas


def avaliar(escolhas, mapa, viagens) -> tuple[float, float]:
    """(acerto, perda) nas paragens onde há mais de uma saída."""
    acertos, perdas = [], []
    for a, b in (lig for v in viagens for lig in v):
        if len(mapa.vizinhos(a)) < 2:
            continue
        probs = aprendizagem.probabilidades_escolha(escolhas, mapa, a)
        maximo = max(probs.values())
        melhores = [x for x, p in probs.items() if p == maximo]
        acertos.append((b in melhores) / len(melhores))  # empate: acerta por sorte
        perdas.append(-math.log(probs[b]))
    return sum(acertos) / len(acertos), sum(perdas) / len(perdas)


def custo_armadilhas(mapa, jogador, escolhas, aprende) -> int:
    """Turnos que as armadilhas custam numa viagem no nível 3."""
    p = Partida(mapa, nivel=3, escolhas=escolhas)
    p.regras = {**p.regras, "aprende": aprende}
    custo = 0
    while not p.chegou():
        b = jogador.escolher(p.pos)
        custo += config.ARMADILHA_CUSTA * (p.pos + b in p.armadilhas)
        p.avancar(b)
    return custo


def medir_jogador(semente) -> list[tuple[float, float, float, float]]:
    """Para cada tamanho de treino: (acerto, perda, turnos com e sem aprendizagem)."""
    mapa, sorte = carregar_mapa(), random.Random(semente)
    jogador = Jogador(mapa, sorte)
    treino = [jogador.viagem() for _ in range(max(TREINOS))]
    teste = [jogador.viagem() for _ in range(VIAGENS_TESTE)]
    linhas = []
    for n in TREINOS:
        escolhas = treinar(treino[:n])
        custos = []
        for aprende in (True, False):
            random.seed(semente)          # a mesma chuva e as mesmas escolhas
            jogador.sorte = random.Random(semente)
            custos.append(sum(custo_armadilhas(mapa, jogador, escolhas, aprende)
                              for _ in range(VIAGENS_CORRIDA)) / VIAGENS_CORRIDA)
        linhas.append((*avaliar(escolhas, mapa, teste), *custos))
    return linhas


def medir(jogadores=JOGADORES, semente=SEMENTE) -> dict[int, tuple]:
    """Média de todos os jogadores para cada número de viagens de treino."""
    with ProcessPoolExecutor(3) as grupo:
        todos = list(grupo.map(medir_jogador, (f"{semente}/{i}" for i in range(jogadores)),
                               chunksize=5))
    return {n: tuple(sum(j[i][k] for j in todos) / jogadores for k in range(4))
            for i, n in enumerate(TREINOS)}


def main():
    args = argparse.ArgumentParser(description="Treina e avalia o modelo de escolhas.")
    args.add_argument("--jogadores", type=int, default=JOGADORES)
    args.add_argument("--semente", type=int, default=SEMENTE)
    a = args.parse_args()
    print(f"{a.jogadores} jogadores simulados, {VIAGENS_TESTE} viagens de teste por jogador, "
          f"semente {a.semente}\n")
    print("| Viagens de treino | Acerto | Perda | Armadilhas com aprendizagem | Sem aprendizagem |")
    print("|---|---|---|---|---|")
    for n, (acerto, perda, com, sem) in medir(a.jogadores, a.semente).items():
        print(f"| {n} | {acerto:.0%} | {perda:.3f} | {com:.2f} turnos | {sem:.2f} turnos |".replace(".", ","))


if __name__ == "__main__":
    main()
