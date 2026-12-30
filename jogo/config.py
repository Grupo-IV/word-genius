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
