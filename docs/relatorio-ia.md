# Inteligência artificial no Word Genius Angola

Grupo 4. Este documento mostra como o jogo cumpre o enunciado e como verificar cada ponto.

## O jogo

O jogador viaja de Luanda a Malanje, resolve desafios de kimbundu em cada paragem e tenta chegar antes do **Kandengue**, um adversário controlado pela inteligência artificial (IA). O jogo está feito em Python e Pygame. A IA está toda no código do projecto, sem bibliotecas externas de IA.

## Resposta ao enunciado

| O enunciado pede | No jogo | Código |
|---|---|---|
| Jogo digital funcional | Abertura, três níveis, vitória e derrota, som, gravação do progresso | `main.py`, `jogo/`, `ecras/` |
| Controlar adversários | O Kandengue age em cada turno que o jogador gasta | `ia/rival.py` |
| Tomar decisões | Decide se usa uma armadilha, quando e em que estrada | `ia/adversario.py` |
| Resolver problemas | Preenche a grelha das palavras cruzadas; forma e explica os plurais | `ia/csp.py`, `ia/regras.py` |
| Planear acções | Calcula o caminho mais curto e refaz o plano em cada paragem | `ia/astar.py`, `ia/rival.py` |
| Aprender com o jogador | Prevê o caminho que o jogador escolhe e as palavras que pode errar | `ia/aprendizagem.py`, `ia/previsao.py` |
| Experiência interactiva | Mapa interactivo, quatro tipos de desafio, explicações a cada erro | `ecras/mapa.py`, `ecras/desafio.py` |
| Desafios progressivos | Três níveis; ganhar um abre o seguinte | `jogo/config.py` (`NIVEIS`), `ecras/nivel.py` |
| Demonstrar os conceitos | O botão **IA** do mapa mostra o raciocínio do momento | `ui/pensar.py` |

## O Kandengue como agente

- **Percebe:** a sua posição, a chuva nas estradas, a posição do jogador e as escolhas que este fez em viagens anteriores.
- **Age:** anda pelo mapa e põe armadilhas.
- **Objectivo:** chegar a Malanje antes do jogador.

A chuva custa 1 turno a mais aos dois e muda sempre que o jogador chega a uma paragem. Uma armadilha custa 2 turnos a mais, só ao jogador.

### 1. Planear: procura A\*

- **Estado:** a paragem actual. **Acção:** seguir uma ligação. **Custo:** turnos da ligação.
- **Avaliação:** f(n) = g(n) + h(n). g(n) são os turnos já gastos; h(n) é o número mínimo de ligações até Malanje.
- **Porque é óptimo:** cada ligação custa pelo menos 1 turno, por isso h(n) nunca exagera o custo (é admissível).
- **Replaneamento:** a procura repete-se em cada paragem, com a chuva desse momento.

Sem chuva, o melhor caminho é Luanda, Porto Amboim, N'dalatando, Camabatela, Cacuso, Malanje, com 7 turnos.

### 2. Decidir: Minimax com cortes alfa-beta (nível 2)

A armadilha é um jogo entre dois adversários:

- **MAX, o Kandengue:** guarda a armadilha ou põe-na numa estrada à frente do jogador.
- **MIN, o jogador:** escolhe a paragem seguinte.
- **Valor:** turnos que o jogador ainda vai gastar até Malanje.

A procura vai até ao fim da viagem, por isso não precisa de uma função de avaliação aproximada. Os cortes alfa-beta evitam analisar ramos que não mudam a decisão. Só há armadilhas onde existe outra saída, para o jogador ter sempre um desvio.

### 3. Aprender para decidir: Expectimax (nível 3)

O Minimax supõe que o jogador escolhe sempre o melhor. No nível 3, o Kandengue usa o que aprendeu. O jogo conta as escolhas de cada jogador e estima:

P(ir de a para b) = (vezes que foi de a para b + 1) / (vezes que saiu de a + número de saídas de a)

O «+1» (suavização de Laplace) evita probabilidades zero quando há poucos dados. O valor de cada posição do jogador passa a ser a média pesada por estas probabilidades. Quem repete sempre o mesmo caminho encontra lá a armadilha; variar o caminho é uma boa defesa.

#### Como o modelo é treinado e avaliado

- **Dados:** as escolhas do próprio jogador. Cada viagem acrescenta os pares (paragem, paragem seguinte) ao histórico, gravado com o progresso.
- **Treino:** contar os pares. É a estimativa de um modelo de Markov de primeira ordem: a escolha depende só da paragem actual. O modelo actualiza-se em cada viagem, sem uma fase de treino à parte.
- **Configuração:** suavização de Laplace com 1 por saída. Sem dados, todas as saídas são igualmente prováveis.
- **Avaliação:** 120 jogadores simulados, cada um com um caminho preferido que segue 80% das vezes. O modelo treina com N viagens e é avaliado em 50 viagens novas do mesmo jogador.

| Viagens de treino | Acerto da previsão | Perda logarítmica | Turnos perdidos em armadilhas, com aprendizagem | Sem aprendizagem (Minimax) |
|---|---|---|---|---|
| 0 | 50% | 0,693 | 1,52 | 1,20 |
| 1 | 63% | 0,648 | 1,78 | 1,20 |
| 3 | 70% | 0,594 | 2,01 | 1,20 |
| 9 | 77% | 0,550 | 2,18 | 1,20 |
| 30 | 80% | 0,522 | 2,27 | 1,20 |

O acerto aproxima-se de 80%, que é o máximo possível com estes jogadores. As duas últimas colunas são médias por viagem no nível 3. São jogadores simulados que seguem o hábito mesmo quando vêem a armadilha; uma pessoa que se desvie perde menos turnos.

Para repetir a avaliação (menos de um minuto, semente 2026):

```powershell
.venv\Scripts\python.exe -m ferramentas.avaliar_aprendizagem
```

## Outras partes da IA

- **Satisfação de restrições:** a grelha das palavras cruzadas é resolvida por retrocesso. Começa pela posição com menos opções (MRV) e usa verificação antecipada.
- **Sistema de regras:** forma o plural pelo prefixo e pelo tipo da palavra, e o Kota explica a regra usada.
- **Previsão de erros:** a probabilidade de errar uma palavra é (erros + 1) / (respostas + 2). O jogo escolhe a palavra que o jogador tem mais probabilidade de errar. As palavras novas começam em 50%, por isso aparecem antes das que ele já sabe. A mesma ordem decide que palavras entram na grelha das cruzadas.
- **Ajuda adaptada:** se a taxa de erro estimada passar de 40%, depois de pelo menos 6 respostas, o Kandengue dá mais 1 turno de avanço.

## Desafios progressivos

| | Nível 1, Fácil | Nível 2, Médio | Nível 3, Difícil |
|---|---|---|---|
| Kandengue | A\* | A\* e Minimax | A\* e Expectimax com aprendizagem |
| Armadilhas | 0 | 1 | 2 |
| Estradas com chuva | 0 | 2 | 3 |
| Palavras do vocabulário | 21 | 36 | 55 |
| Respostas erradas nos cartões | De qualquer tema | Do mesmo tema | Do mesmo tema |
| Pistas por desafio | Sem limite | 1 | 0 |
| Letras dadas em «Forma a palavra» | 2 | 1 | 0 |
| Cartões | Kimbundu para português | Kimbundu para português | Português para kimbundu |
| Acertos seguidos à primeira que atrasam o Kandengue 1 turno | Não há | 3 | 2 |

A dificuldade foi medida com viagens simuladas, 150 por caso. O jogador simulado segue sempre o melhor caminho do momento:

| Probabilidade de falhar cada tentativa | Nível 1 | Nível 2 | Nível 3 |
|---|---|---|---|
| 0% | 100% de vitórias | 98% | 91% |
| 15% | 99% | 77% | 69% |
| 30% | 79% | 43% | 35% |

## Como demonstrar na apresentação

1. Começa uma viagem no nível 1 e carrega em **IA**: aparece o plano do A\*.
2. Ganha a viagem para abrir o nível 2.
3. No nível 2, viaja até aparecer «Cuidado, armadilha!» e carrega em **IA**: vês as posições analisadas, os ramos cortados e os turnos que a armadilha custa.
4. No nível 3, repara na parte «Aprende contigo»: as percentagens mudam conforme os caminhos que já escolheste, e a janela diz com quantas escolhas o modelo aprendeu.

## Testes

```powershell
.venv\Scripts\python.exe -m unittest discover -s testes -t .
```

Os testes da IA estão em `testes/test_ia.py` e `testes/test_adversario.py`. Entre outras coisas, confirmam que:

- o Minimax e o Expectimax dão o mesmo valor que uma procura completa sem cortes;
- o Kandengue muda de caminho quando as estradas mudam;
- a armadilha muda de sítio conforme o que o jogo aprendeu;
- a dificuldade cresce de nível para nível e todos se podem ganhar.

## Limitações

- As 55 palavras vêm de um dicionário antigo e falta revê-las com um falante de kimbundu. A lista está em `docs/palavras.md`.
- As regras do plural servem para as palavras do jogo e não para toda a língua.
- A aprendizagem precisa de algumas viagens para se notar.
