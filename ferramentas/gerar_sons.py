"""Gera os efeitos sonoros e a música do jogo em ``recursos/sons/``.

Tudo é sintetizado aqui, só com a biblioteca padrão: notas de lâmina
dedilhada, a lembrar um quissanje. Não faz parte do jogo.
As gravações das palavras (``recursos/sons/palavras/<palavra>.ogg`` ou
``.wav``) têm de ser feitas por um falante de kimbundu e não são geradas.

    python ferramentas/gerar_sons.py
"""

import math
import random
import struct
import wave
from pathlib import Path

DESTINO = Path(__file__).resolve().parent.parent / "recursos" / "sons"
TAXA = 22050


def nota(pista, inicio, midi, dur=0.9, vol=0.3, circular=False):
    f = 440 * 2 ** ((midi - 69) / 12)
    n0, n = int(inicio * TAXA), int(dur * TAXA)
    for i in range(n):
        t = i / TAXA
        env = min(1, t / 0.004) * math.exp(-4.2 * t / dur) * min(1, (n - i) / 400)
        s = (math.sin(2 * math.pi * f * t)
             + 0.35 * math.exp(-7 * t) * math.sin(2 * math.pi * 2.01 * f * t)
             + 0.18 * math.exp(-16 * t) * math.sin(2 * math.pi * 5.4 * f * t))
        k = n0 + i
        if circular:
            k %= len(pista)
        if k < len(pista):
            pista[k] += vol * env * s


def batida(pista, inicio, vol=0.12):
    ruido = random.Random(int(inicio * 1000))
    n0 = int(inicio * TAXA)
    for i in range(int(0.05 * TAXA)):
        if n0 + i < len(pista):
            pista[n0 + i] += vol * math.exp(-i / 180) * ruido.uniform(-1, 1)


def gravar(nome, pista):
    pico = max(0.9, max(abs(s) for s in pista))
    dados = b"".join(struct.pack("<h", int(s / pico * 0.85 * 32767)) for s in pista)
    with wave.open(str(DESTINO / f"{nome}.wav"), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(TAXA)
        w.writeframes(dados)
    print("  ->", nome, f"{len(pista) / TAXA:.1f}s")


def efeito(nome, dur, notas):
    pista = [0.0] * int(dur * TAXA)
    for inicio, midi, d, vol in notas:
        nota(pista, inicio, midi, d, vol)
    gravar(nome, pista)


def musica():
    tempo = 0.27                      # duração de uma colcheia
    compassos = 16
    pista = [0.0] * int(compassos * 8 * tempo * TAXA)
    baixo = [45, 45, 50, 45, 52, 50, 45, 52]
    escala = [57, 60, 62, 64, 67, 69, 72, 74]
    acaso = random.Random(4)
    motivos = [[(p, acaso.choice(escala)) for p in range(8) if acaso.random() < 0.62]
               for _ in range(4)]
    for c in range(compassos):
        t0 = c * 8 * tempo
        b = baixo[(c // 2) % 8]
        for p, m in ((0, b), (3, b + 7), (6, b + 12)):
            nota(pista, t0 + p * tempo, m, 1.4, 0.26, circular=True)
        for p, m in motivos[(0, 1, 0, 2, 0, 1, 3, 2)[c % 8]]:
            nota(pista, t0 + p * tempo, m, 0.9, 0.2, circular=True)
        for p in (0, 2, 3, 5, 6):
            batida(pista, t0 + p * tempo, 0.06 if p else 0.1)
    gravar("musica", pista)


def main():
    DESTINO.mkdir(parents=True, exist_ok=True)
    efeito("clique", 0.14, [(0, 76, 0.14, 0.35)])
    efeito("viagem", 0.8, [(0, 60, 0.4, 0.35), (0.14, 64, 0.4, 0.35), (0.28, 67, 0.5, 0.35)])
    efeito("certo", 1.0, [(0, 72, 0.5, 0.4), (0.11, 76, 0.5, 0.4), (0.22, 79, 0.5, 0.4),
                          (0.33, 84, 0.65, 0.45)])
    efeito("errado", 0.7, [(0, 58, 0.4, 0.45), (0.17, 53, 0.5, 0.45)])
    efeito("pista", 0.7, [(0, 81, 0.4, 0.3), (0.1, 88, 0.6, 0.3)])
    efeito("vitoria", 2.4, [(0, 60, 0.6, 0.4), (0.16, 64, 0.6, 0.4), (0.32, 67, 0.6, 0.4),
                            (0.48, 72, 0.9, 0.45), (0.8, 69, 0.6, 0.4), (0.96, 72, 1.4, 0.4),
                            (0.96, 76, 1.4, 0.4), (0.96, 79, 1.4, 0.4)])
    efeito("derrota", 1.8, [(0, 64, 0.6, 0.4), (0.25, 62, 0.6, 0.4), (0.5, 57, 1.2, 0.45)])
    efeito("abertura", 2.6, [(0, 45, 2.2, 0.45), (0.15, 57, 1.5, 0.35), (0.35, 64, 1.5, 0.35),
                             (0.55, 69, 1.5, 0.35), (0.8, 76, 1.7, 0.4)])
    musica()


if __name__ == "__main__":
    main()
