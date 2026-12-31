# Word Genius Angola: guia do projecto (versão 2)

28 de Dezembro de 2026 · Grupo 4

> Este guia é o plano com que o jogo começou e fica como registo. O jogo final tem mais do que está aqui: três níveis, chuva, armadilhas e um Kandengue que decide e aprende. O estado actual está no [README](../README.md) e em [relatorio-ia.md](relatorio-ia.md).

## O que mudou

A versão 1 pedia um protótipo visual. Esta versão descreve o jogo final, em Python e Pygame, com a inteligência artificial a funcionar. O mapa, os custos, as palavras e a pontuação mantêm-se iguais.

| Assunto | Versão 1 | Versão 2 | Estado |
| --- | --- | --- | --- |
| Entrega | Protótipo no Claude Design | Jogo em Python e Pygame, com o protótipo como modelo | No jogo |
| Estilo visual | Imagem anexada como inspiração | Proposta D, com personagens, logótipo e paisagens próprios | No jogo |
| Caminho do Kandengue | Sequência fixa A-C-E-G-J-K | Calculado por A\* | No jogo |
| Palavras cruzadas | Grelha fixa | Preenchidas por um solucionador de restrições (CSP) | No jogo |
| «O jogo prevê que podes errar» | Valores de exemplo | Calculado a partir das respostas do jogador | No jogo |
| Explicação do plural | Texto fixo para «mutu» | Regras que o Kota aplica a cada palavra | No jogo |
| Ordem das respostas | A certa vinha primeiro | Baralhada em cada desafio | No jogo |
| Botão «Pista (−2)» | Só dizia o custo | Tem um efeito definido em cada desafio | No jogo |
| Kandengue chega primeiro | Não dizia o que acontece ao jogador | O jogador continua até à Chegada e só depois vê o resultado | No jogo |
| Filtro do dicionário | Por região | Por tema, porque cada palavra pode sair em qualquer região | No jogo |
| Gravação | Durante a partida | Jogadores, partida e progresso ficam guardados em ficheiro | No jogo |
| Avanço do jogador | Não existia | 2 turnos de avanço, para a vitória ficar ao alcance | No jogo |

## O jogo e as regras

O jogador aprende kimbundu numa viagem de Luanda a Malanje: escolhe o caminho, resolve desafios de palavras e tenta chegar antes do Kandengue. O jogo é para todas as idades, por isso não menciona idades, classes nem escola.

- **Kota:** tutor idoso e simpático, que dá pistas e explica os erros.
- **Kandengue:** viajante rival, jovem e alegre.

### Turnos

- Avançar gasta os turnos da ligação, no momento em que o jogador carrega em «Começar desafio».
- Cada erro custa 1 turno.
- Dois erros seguidos fazem o Kandengue perder 1 turno. A contagem recomeça depois disso e a cada resposta certa.
- O Kandengue avança conforme os turnos que o jogador gasta.
- Em caso de empate, ganha o jogador.
- Se o Kandengue chegar primeiro, o jogador continua a viagem e vê o resultado quando chegar a Malanje.

### Pontos

| Situação | Pontos |
| --- | --- |
| Certo à primeira | 10 |
| Certo à segunda | 5 |
| Certo depois disso | 2 |
| Cada pista usada | −2 no ganho desse desafio, nunca abaixo de zero |
| Chegar primeiro | +20 |

### Avanço do jogador

Sem avanço, o jogador só ganha se fizer o único caminho de 7 turnos sem nenhum erro. Por isso tem 2 turnos de avanço: o Kandengue só começa a andar no terceiro turno gasto.

| Avanço | Caminhos que ganham sem erros (de 9) | Erros isolados permitidos no melhor caminho |
| --- | --- | --- |
| 0 turnos | 1 | 0 |
| 1 turno | 4 | 1 |
| **2 turnos (escolhido)** | **7** | **2** |
| 3 turnos | 9 | 3 |

## Mapa

O mapa tem 11 paragens em 5 regiões, e só se avança para paragens ligadas à actual, em direcção à Chegada.

| Paragem | Região | Avança para (custo em turnos) |
| --- | --- | --- |
| A | Luanda (Partida) | B (1), C (2) |
| B | Bengo | D (2), E (3) |
| C | Cuanza-Sul | E (1), F (1) |
| D | Bengo | G (2) |
| E | Cuanza-Norte | G (1), H (2) |
| F | Cuanza-Sul | H (3) |
| G | Cuanza-Norte | I (3), J (1) |
| H | Cuanza-Sul | J (2) |
| I | Malanje | K (1) |
| J | Malanje | K (2) |
| K | Malanje (Chegada) | fim da viagem |

O melhor caminho é A-C-E-G-J-K e custa 7 turnos.

- As letras servem só para este guia: no jogo não aparecem.
- O mapa mostra a posição de «Tu» e do Kandengue, os turnos, os pontos, o custo de cada ligação e a legenda das regiões.
- O melhor caminho só é revelado no ecrã do Resultado.

## Desafios e dicionário

Cada paragem tem um de quatro tipos de desafio. As respostas aparecem baralhadas e uma resposta errada fica assinalada com cor, ícone e texto.

| Desafio | Paragens | O que o jogador faz | O que a pista faz |
| --- | --- | --- | --- |
| Cartões | B, C, F, K | Escolhe o significado entre 4 respostas | Elimina uma resposta errada |
| Forma a palavra | D, E | Ordena as letras soltas de MUXIMA, com M e U já colocados | Coloca a letra seguinte |
| Palavras cruzadas | G, I | Escreve MENYA, KIMA e KAMBA, com MUXIMA já preenchida | Revela uma letra |
| Desafio do plural | H, J | Escolhe o plural de «mutu» entre 3 respostas | O Kota pergunta: «mutu é uma pessoa ou uma coisa?» |

### Cartões

| Paragens | Palavra | Respostas (certa a negrito) |
| --- | --- | --- |
| B, C | muxima | **coração**, caminho, água, pessoa |
| F | menya | **água**, coração, coisa, amigo |
| K | kima | **coisa**, pessoa, água, coração |

### Desafio do plural

Respostas: **atu**, mitu, imutu. Em caso de erro, o Kota diz: «Quase! «mutu» começa por mu- e é uma pessoa. As pessoas trocam mu- por a-. O plural é atu.» É o único desafio em que a explicação mostra a resposta.

### Dicionário

| Palavra | Significado | Plural | Tipo |
| --- | --- | --- | --- |
| muxima | coração | mixima | coisa |
| mutu | pessoa | atu | pessoa |
| kima | coisa | ima | coisa |
| menya | água | — | coisa |
| kamba | amigo | — | pessoa |

- O tipo é novo: não aparece no ecrã, mas as regras do plural precisam dele.
- Uma palavra fica descoberta quando o jogador acerta no desafio dela. Até lá aparece «Por descobrir».
- Estas cinco são as primeiras que o jogo ensina. O jogo tem agora 55, tiradas do dicionário de Assis Júnior. A lista completa está em `docs/palavras.md` e **falta confirmá-la com um falante de kimbundu**.

## Inteligência artificial

O jogo usa seis técnicas, cada uma ligada a algo que o jogador vê. É esta a parte que o protótipo não tem.

| Técnica | Onde aparece no jogo | Ficheiro |
| --- | --- | --- |
| Procura A\* | Caminho do Kandengue e «Melhor caminho» no Resultado | `ia/astar.py` |
| Satisfação de restrições (CSP) | Palavras cruzadas | `ia/csp.py` |
| Sistema de regras | Explicações do Kota sobre o plural | `ia/regras.py` |
| Previsão probabilística | «O jogo prevê que podes errar» | `ia/previsao.py` |
| Minimax e Expectimax | Armadilhas do Kandengue nos níveis 2 e 3 | `ia/adversario.py` |
| Aprendizagem | Previsão do caminho que o jogador escolhe | `ia/aprendizagem.py` |

A versão actual da IA e dos três níveis está descrita em `docs/relatorio-ia.md`.

### Procura A\*

- **Estado:** a paragem actual. **Acção:** seguir uma ligação. **Custo:** os turnos dessa ligação. **Objectivo:** K.
- **Função:** f(n) = g(n) + h(n), em que g é o custo já gasto.
- **Heurística:** h(n) = número mínimo de ligações até K. Como cada ligação custa pelo menos 1 turno, h nunca exagera o custo e a solução é óptima.

| Paragem | A | B, C | D, E, F | G, H | I, J | K |
| --- | --- | --- | --- | --- | --- | --- |
| h(n) | 5 | 4 | 3 | 2 | 1 | 0 |

Resultado esperado: A-C-E-G-J-K, com custo 7. O A\* expande 10 paragens e a procura sem heurística expande 11. O mapa é pequeno, por isso a diferença também é.

### Palavras cruzadas por CSP

- **Variáveis:** as 4 posições da grelha.
- **Domínios:** as palavras do dicionário com o comprimento certo.
- **Restrições:** letras iguais nos cruzamentos e nenhuma palavra repetida.
- **Resolução:** retrocesso, a começar pela variável com menos opções (MRV) e com verificação antecipada.

| Posição | Começa em (linha, coluna) | Letras | Solução |
| --- | --- | --- | --- |
| Horizontal | (2,1) | 6 | MUXIMA |
| Vertical 1 | (1,4) | 4 | KIMA |
| Vertical 2 | (1,6) | 5 | KAMBA |
| Vertical 3 | (2,1) | 5 | MENYA |

Com 5 palavras só existe esta solução, por isso a grelha sai sempre igual. Para gerar grelhas diferentes é preciso mais vocabulário validado.

### Regras do Kota

As regras são avaliadas por ordem, com o prefixo e o tipo da palavra:

1. Se começa por mu- e é uma pessoa, troca mu- por a-: mutu, atu.
2. Se começa por mu- e é uma coisa, troca mu- por mi-: muxima, mixima.
3. Se começa por ki-, retira o k: kima, ima.
4. Se nenhuma regra se aplica, o plural é «—»: menya, kamba.

O Kota explica a regra que foi usada. As regras descrevem as palavras do jogo e não o kimbundu todo. Com as palavras novas há mais duas: ka- passa a tu- nas coisas pequenas, e um grupo de palavras junta ji- no início.

### Previsão de erro

Para cada palavra: probabilidade de errar = (erros + 1) ÷ (respostas + 2). É uma estimativa bayesiana, que começa em 50% e se ajusta a cada resposta.

Exemplo: 2 erros em 3 respostas dão (2 + 1) ÷ (3 + 2) = 60%. O ecrã Progresso mostra as duas palavras com maior valor, entre as que o jogador já respondeu.

## Ecrãs e estilo visual

O modelo de todos os ecrãs é o [protótipo no Claude Design](https://claude.ai/code/artifact/37158730-fc9f-4201-8ca3-147ebc4f1a9e): a Página 1 tem o jogo e a Página 2 tem as imagens para exportar.

| N.º | Ecrã | O que tem de fazer |
| --- | --- | --- |
| 1 | Início | «Continuar» só fica activo com uma partida em curso |
| 2 | Quem está a jogar? | Três jogadores e «Novo jogador», só com alcunha |
| 3 | Como se joga | Quatro passos e «Entendi» |
| 4 | Mapa | Paragens abertas em destaque, «Tu» e Kandengue |
| 5 | Entrada na paragem | Região, desafio, custo, «Começar desafio», «Escolher outro caminho» |
| 6 a 9 | Desafios | Cartões, Forma a palavra, Palavras cruzadas, Desafio do plural |
| 10 | Resposta certa | «Muito bem!», pontos, palavra e significado |
| 11 | Resposta errada | Explicação do Kota, «Perdeste 1 turno», «Tentar de novo» |
| 12 | Fim | «Chegaste primeiro!» ou «O Kandengue chegou primeiro» |
| 13 | Resultado | Pontos, palavras aprendidas e a rever, os dois caminhos comparados |
| 14 | Dicionário | Pesquisa sem distinguir acentos e filtro por tema |
| 15 | Progresso | Palavras dominadas e difíceis, respostas certas por jogo, previsão |
| 16 | Pausa e definições | Som, Música, Continuar, Como se joga, Sair para o Início |

### Estilo

- **Janela:** 1280×720, horizontal, com a mesma barra superior em todos os ecrãs.
- **Letras:** Fredoka nos títulos e botões, Nunito no texto. Ambas são gratuitas no Google Fonts.
- **Texto:** português europeu, grande e bem contrastado, sem slogans nem etiquetas a mais.
- **Certo e errado:** distinguem-se sempre por cor, ícone e texto.

| Uso | Cor |
| --- | --- |
| Fundo | #F3ECDF |
| Preto, Malanje | #121212 |
| Vermelho, Luanda, botão principal | #C8102E |
| Dourado, Bengo | #EAB308 |
| Verde, Cuanza-Norte, certo | #1F6B4A |
| Azul, Cuanza-Sul | #23697A |

## Construção em Python e Pygame

As regras e a IA ficam separadas do desenho dos ecrãs, para poderem ser testadas sem abrir a janela do jogo.

| Ficheiro ou pasta | Responsabilidade |
| --- | --- |
| `main.py` | Abre a janela, trata os eventos e muda de ecrã |
| `dados/mapa.json` | Paragens, regiões, posições e custos |
| `dados/palavras.json` | Dicionário: palavra, significado, plural, tipo, tema, nível, página de origem |
| `jogo/partida.py` | Turnos, pontos, Kandengue, vitória e derrota |
| `jogo/desafios.py` | Os quatro desafios, as pistas e a correcção |
| `jogo/gravacao.py` | Guarda e lê jogadores, partida e progresso em JSON |
| `ia/` | A\*, CSP, regras do plural e previsão |
| `ecras/` | Um ficheiro por ecrã |
| `ui/` | Cores, letras, botões, janelas e barra superior |
| `recursos/` | Imagens exportadas do protótipo, letras e sons |
| `testes/` | Testes das regras e da IA |

### Gravação

- O jogo grava depois de cada resposta e ao sair.
- Cada jogador tem os seus acertos e erros por palavra e o número de respostas certas por jogo.
- Se o ficheiro não existir ou estiver estragado, o jogo começa com dados vazios, sem parar.

### Som

- «Ouvir» toca a gravação da palavra, feita por um falante de kimbundu.
- Enquanto uma gravação não existir, aparece «Som disponível em breve».
- «Som» e «Música» ligam e desligam o áudio e a escolha fica guardada.

## Ordem de trabalho

O prazo é 28 de Dezembro de 2026. Os três elementos trabalham em paralelo e juntam o código no fim de cada etapa, para haver sempre uma versão que abre e se joga.

| Etapa | Elemento 1: IA | Elemento 2: regras | Elemento 3: ecrãs |
| --- | --- | --- | --- |
| 1. Base | A\* e CSP, com testes | Dados em JSON, turnos, pontos, Kandengue | Janela, barra superior, botões, Início e Mapa |
| 2. Partida completa | Regras do plural e explicações do Kota | Quatro desafios, pistas e correcção | Ecrãs 5 a 13 |
| 3. Resto do jogo | Previsão de erro | Gravação e jogadores | Dicionário, Progresso, Como se joga, Definições |
| 4. Fecho | Relatório da parte de IA | Testes e correcções | Som, imagens e revisão dos textos |

A etapa 2 é o ponto mais importante: a partir daí já existe um jogo que se pode mostrar.

## Verificação antes de entregar

Os pontos assinalados são confirmados pelos testes automáticos. Os outros têm de ser vistos por uma pessoa.

- [x] Uma partida completa chega ao fim com vitória e outra com derrota
- [x] O A\* devolve A-C-E-G-J-K com custo 7
- [x] O CSP preenche a grelha e o jogo aceita as respostas certas
- [x] As regras dão o plural certo para todas as palavras
- [x] A previsão muda depois de um erro e depois de um acerto
- [x] Ao fechar e abrir o jogo, «Continuar» retoma a partida
- [ ] Todos os botões funcionam e todos os ecrãs têm saída
- [ ] Não há texto cortado, sobreposto ou fora deste guia
- [ ] O jogo abre noutro computador só com as instruções do README

## Decisões do grupo

- [x] Aceitar os 2 turnos de avanço do jogador
- [ ] Escolher quem fica com cada coluna da ordem de trabalho
- [ ] Encontrar um falante de kimbundu para rever as palavras e gravar os sons
- [ ] Comparar este guia com o enunciado do professor e acrescentar o que faltar
