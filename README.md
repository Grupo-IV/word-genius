# Word Genius Angola: A Viagem das Palavras

Jogo educativo em Python + Pygame para aprender palavras do kimbundu numa
viagem pelo mapa. O jogador avança de paragem em paragem, resolve desafios de
vocabulário e tenta chegar ao destino antes do Kandengue.

Esta é a **Fase 1**: todo o frontend está construído e o jogo é jogável do
início ao resultado, com vitória e derrota. A inteligência artificial (procura
do melhor caminho, palavras cruzadas, regras do plural e previsão de erros)
ainda não está implementada — os ecrãs usam dados de exemplo de
`dados/exemplo.json` através de funções em `ia/`, marcadas com `# FASE 2`.

## Requisitos

- Windows 10 ou 11
- Python 3.12 ou superior (testado em 3.14)

## Instalação (Windows)

Abre o PowerShell na pasta do projeto e corre:

```powershell
py -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Jogar

```powershell
.venv\Scripts\python.exe main.py
```

A janela abre em 1280×720 e pode ser redimensionada sem distorcer o jogo.

### Controlos

- **Rato** para clicar nos botões, paragens e opções dos desafios.
- **Tab** / **Shift+Tab** para mover o foco entre botões; **Enter** para o
  ativar.
- **Esc** fecha a janela aberta ou abre a pausa.
- Nos desafios de escrever (palavras cruzadas, escolher o nome do jogador)
  escreve-se com o teclado.

### Como se joga

1. Em **Novo jogo**, escolhe um jogador (ou cria um).
2. No **mapa**, clica numa paragem vizinha para viajar. Cada ligação custa
   turnos.
3. Resolve o **desafio** da paragem. Acertar à primeira dá 10 pontos, à segunda
   5, e depois 2. Cada pista desconta 2 pontos (nunca abaixo de 0).
4. Cada erro custa 1 turno; dois erros seguidos fazem o Kandengue perder 1 turno.
5. Chega ao destino antes do Kandengue para ganhar (+20 pontos). Em caso de
   empate, ganha o jogador.
6. No **resultado** vês o teu caminho, o melhor caminho e as palavras aprendidas.

## Testes

Os testes das regras e da navegação correm sem abrir a janela:

```powershell
.venv\Scripts\python.exe -m unittest discover -s testes -t .
```

## Estrutura

```
main.py            arranque, janela e ciclo do jogo
jogo/              regras da partida, desafios e configuração (sem Pygame)
ia/                funções de exemplo para a Fase 2 (A*, cruzadas, plural, previsão)
ecras/             um ficheiro por ecrã
ui/                tema, componentes, barra superior e janelas
dados/             mapa, palavras e dados de exemplo (JSON)
recursos/          imagens, letras (tipos de letra) e sons
testes/            testes das regras e da navegação
docs/              guia do jogo e protótipo de referência
```

## Configuração

As regras ajustáveis estão em `jogo/config.py`. Em particular,
`AVANCO_JOGADOR` controla quantos turnos o jogador anda antes de o Kandengue
começar a mexer-se (está a 0, por decidir pelo grupo).

## O que falta para a Fase 2

As funções em `ia/` devolvem dados de exemplo e devem ser substituídas por:

- `ia/astar.py` — procura do melhor caminho no mapa (A*).
- `ia/csp.py` — preenchimento das palavras cruzadas (CSP).
- `ia/regras.py` — regras do plural do kimbundu.
- `ia/previsao.py` — previsão das palavras que o jogador tende a errar.

Fica também para a Fase 2 a gravação do progresso em ficheiro.
