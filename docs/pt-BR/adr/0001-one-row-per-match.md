[English](../../adr/0001-one-row-per-match.md) | **Português**

# 0001: Uma linha por partida

**Status:** aceito, confirmado na versão 2 | **Arquitetos:** Mário Vasconcelos e Sophie Pyxis

## Contexto

Com uma linha por jogador, as dez linhas de uma partida caíam dos dois lados da divisão. O modelo via a resposta do teste.

## Decisão

Montar uma linha por partida. O resultado pertence à partida, não ao jogador.

## Opções recusadas

- Uma linha por jogador com divisão agrupada. É válida, mas responde a outra pergunta: como um jogador se sai.

## Consequências

- Dez vezes menos linhas, e uma contagem honesta de fatos independentes.
- A ordem das partidas ainda importa. A versão 1 as embaralhava; veja o [0006](0006-time-order-and-proper-scores.md).

## Hora de mudar

Quando a pergunta for sobre jogadores e não sobre drafts.

## Fonte

Kaufman, Rosset, Perlich e Stitelman (2012), na [lista de fontes](../references.md).
