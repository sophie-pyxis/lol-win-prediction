[English](../../adr/0003-linear-signed-features.md) | **Português**

# 0003: Azul é +1 e vermelho é -1

**Status:** substituído pelo [0005](0005-dynamic-bradley-terry.md) | **Arquiteta:** Sophie Pyxis

## Contexto

Um modelo que vê dois lados separados pode dar chances que não somam um.

## Decisão

Usar escolhas com sinal em uma regressão logística.

## Por que foi substituído

As escolhas com sinal ficam. A promessa "trocar os times troca a resposta" estava errada. O modelo tinha uma constante escondida, que é a vantagem do lado azul. Com uma vantagem clara, um draft e o seu espelho somaram 1,19 na revisão. A penalidade era o padrão de uma biblioteca, que ninguém tinha escolhido, e nenhuma força tinha intervalo.
