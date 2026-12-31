"""Constantes de configuração do jogo.

Este ficheiro não importa o Pygame: guarda apenas valores (regras, pontos,
dimensões e caminhos) para poderem ser usados tanto pelos ecrãs como pelos
testes das regras.
"""

from pathlib import Path

# ---------------------------------------------------------------------------
# Janela
# ---------------------------------------------------------------------------
LARGURA = 1280
ALTURA = 720
TITULO = "Word Genius Angola: A Viagem das Palavras"
FPS = 60

# ---------------------------------------------------------------------------
# Regras da partida
# ---------------------------------------------------------------------------
# Avanço do jogador: o Kandengue só começa a andar depois de o jogador gastar
# este número de turnos. 2 é a proposta do guia (7 dos 9 caminhos ganham sem
# erros); com 0 só ganha quem fizer o melhor caminho sem errar.
AVANCO_JOGADOR = 2

# Níveis: cada um dá ao Kandengue mais inteligência e tira ajudas ao jogador.
#   avanco      turnos que o jogador anda antes de o Kandengue partir
#   chuva       ligações com chuva (+1 turno para os dois), que muda a cada paragem
#   armadilhas  quantas o Kandengue pode usar (só atrasam o jogador)
#   aprende     prevê o jogador pelas escolhas anteriores (Expectimax) em vez de
#               supor que joga sempre o melhor (Minimax)
#   pistas      máximo por desafio (None = sem limite)
#   fixas       letras já postas em «Forma a palavra»
#   inverso     cartões do português para o kimbundu
#   embalo      acertos seguidos à primeira que fazem o Kandengue perder 1 turno
NIVEIS = {
    1: {"nome": "Fácil", "avanco": AVANCO_JOGADOR, "chuva": 0, "armadilhas": 0,
        "aprende": False, "pistas": None, "fixas": 2, "inverso": False,
        "embalo": None},
    2: {"nome": "Médio", "avanco": 2, "chuva": 2, "armadilhas": 1,
        "aprende": False, "pistas": 1, "fixas": 1, "inverso": False,
        "embalo": 3},
    3: {"nome": "Difícil", "avanco": 2, "chuva": 3, "armadilhas": 2,
        "aprende": True, "pistas": 0, "fixas": 0, "inverso": True,
        "embalo": 2},
}
CHUVA_CUSTA = 1
ARMADILHA_CUSTA = 2

# Pesquisa A* do Kandengue: f(n) = g(n) + peso × h(n).
#   0  ignora a heurística (custo uniforme): óptimo, mas analisa mais paragens
#   1  A* normal: óptimo
#   2  confia de mais na heurística: analisa menos, mas faz 8 turnos em vez de 7
PESO_HEURISTICA = 1

# Pontos
PONTOS_PRIMEIRA = 10   # certo à primeira
PONTOS_SEGUNDA = 5     # certo à segunda
PONTOS_DEPOIS = 2      # certo depois disso
PISTA_PENALIZACAO = 2  # cada pista: -2 no ganho do desafio, nunca abaixo de 0
BONUS_CHEGADA = 20     # chegar primeiro

# Turnos
ERRO_CUSTA_TURNOS = 1          # cada erro custa 1 turno ao jogador
ERROS_SEGUIDOS_PARA_RIVAL = 2  # 2 erros seguidos fazem o Kandengue perder 1 turno
RIVAL_PERDE_TURNOS = 1

# Modo demonstração: probabilidade de o Viajante falhar cada tentativa num desafio
DEMO_ERRO = 0.15

# ---------------------------------------------------------------------------
# Caminhos
# ---------------------------------------------------------------------------
RAIZ = Path(__file__).resolve().parent.parent
DADOS = RAIZ / "dados"
RECURSOS = RAIZ / "recursos"
IMAGENS = RECURSOS / "imagens"
LETRAS = RECURSOS / "letras"
SONS = RECURSOS / "sons"

MAPA_JSON = DADOS / "mapa.json"
PALAVRAS_JSON = DADOS / "palavras.json"
ANGOLA_JSON = DADOS / "angola.json"
PROVINCIAS_JSON = DADOS / "provincias.json"
