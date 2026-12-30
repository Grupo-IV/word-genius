# Word Genius Angola: A Viagem das Palavras

Jogo educativo em Python + Pygame para aprender palavras do kimbundu numa
viagem pelo mapa. O jogador avança de paragem em paragem, resolve desafios de
vocabulário e tenta chegar ao destino antes do Kandengue.

O jogo está completo: começa com a abertura do Grupo 4, tem um mapa
interactivo de Angola, quatro tipos de desafio com inteligência artificial,
som e música, e guarda o progresso de cada jogador.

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

O jogo é desenhado à resolução do monitor, por isso fica nítido em qualquer
tamanho de janela. Em **Definições**, «Imagem» tem três opções: *Automática*
(baixa a resolução só se o computador não acompanhar), *Alta* e *Leve* (para
computadores mais lentos).

### Controlos

- **Rato** para clicar nos botões, paragens e opções dos desafios.
- **Tab** / **Shift+Tab** para mover o foco entre botões; **Enter** para o
  ativar.
- **Esc** fecha a janela aberta ou abre a pausa. **F11** liga o ecrã inteiro.
- No **mapa**: roda do rato para aproximar, arrastar para mover, clicar numa
  paragem para viajar.
- Teclas **1** a **4** escolhem uma resposta nos cartões e no plural.
- Nos desafios de escrever (palavras cruzadas, formar a palavra, nome do jogador)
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

O Kandengue só parte depois de o jogador gastar 2 turnos.

### Aprender

- O Kota ensina cada palavra nova antes de a perguntar e explica cada erro.
- Quando já conheces a palavra de um desafio, o jogo escolhe a que prevê que
  podes errar, para a treinares.
- No mapa, **Explorar** mostra a capital e uma curiosidade de cada província, e
  **«Onde fica?»** é um jogo de dez perguntas para as encontrar.

## Testes

Os testes das regras e da navegação correm sem abrir a janela:

```powershell
.venv\Scripts\python.exe -m unittest discover -s testes -t .
```

## Estrutura

```
main.py            arranque, janela, resolução e ciclo do jogo
jogo/              regras da partida, desafios, províncias e gravação (sem Pygame)
ia/                A*, palavras cruzadas (CSP), regras do plural e previsão de erros
ecras/             um ficheiro por ecrã
ui/                desenho, tema, componentes, mapa, som, barra e janelas
dados/             paragens, palavras, províncias e fronteiras (JSON)
recursos/          imagens, tipos de letra e sons
ferramentas/       geram as imagens, os sons e as fronteiras (não são precisas para jogar)
testes/            regras, IA, navegação e partidas completas jogadas com cliques
docs/              guia do jogo e protótipo de referência
```

## Configuração

As regras ajustáveis estão em `jogo/config.py`. Em particular,
`AVANCO_JOGADOR` controla quantos turnos o jogador anda antes de o Kandengue
começar a mexer-se (2, a proposta do guia).

O progresso fica em `%LOCALAPPDATA%\WordGeniusAngola\gravacao.json`. Apagar esse
ficheiro recomeça tudo do zero.

## O que falta

- Rever as cinco palavras com um falante de kimbundu.
- Gravar os sons das palavras: basta pôr `muxima.ogg` (ou `.wav`), etc., em
  `recursos/sons/palavras/` para o botão «Ouvir» funcionar.

## Fontes

- Fronteiras: [Natural Earth](https://www.naturalearthdata.com), domínio público.
  O mapa usa as 18 províncias anteriores à divisão administrativa de 2024.
- Personagens e cenas: originais, desenhadas por `ferramentas/gerar_personagens.py`.
- Sons e música: sintetizados por `ferramentas/gerar_sons.py`.
