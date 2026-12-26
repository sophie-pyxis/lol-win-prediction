[English](../../adr/0007-no-pair-effects.md) | **Português**

# 0007: Sem efeitos de pares no modelo adotado

**Status:** aceito | **Arquiteta:** Sophie Pyxis

## Contexto

Dois campeões podem se ajudar, e um pode anular o outro. Para 30 campeões, isso significa mais 870 efeitos. Jogos reais têm várias vezes mais campeões, e os pares crescem com o quadrado desse número.

## Decisão

Manter uma força por campeão. O modelo de pares fica no código como rival e é testado em toda execução.

## Evidência

- Na temporada principal, os pares melhoram a log loss em 0,0008 (intervalo de 0,0002 a 0,0013). Conhecer a verdade melhoraria em 0,0077.
- A acurácia não melhora.
- Com 300 partidas por patch, os pares pioraram a previsão em média (0,0006), e bem mais em um de quatro mundos (0,0027).
- Com 1.000 partidas por patch, os pares ajudaram nos quatro mundos.

## Opções recusadas

- Adotar o modelo de pares porque a diferença é significativa. Significativo não é o mesmo que útil: é um décimo do ganho possível, e ninguém consegue ler 870 números.
- Uma rede neural sobre drafts, como a NeuralAC. Ela precisa de muito mais partidas e não dá um intervalo simples por campeão.

## Consequências

- Os intervalos dos campeões populares são curtos demais, porque os efeitos de pares vazam para as forças. Esse custo está medido e escrito nos limites.

## Hora de mudar

Quando um teste em ordem de tempo mostrar um ganho que muda uma decisão, ou quando a pergunta for sobre pares.
