[English](../../adr/0002-validated-join.md) | **Português**

# 0002: Junções declaram o que esperam

**Status:** substituído pelo [0004](0004-typed-keys-and-counted-refusals.md) | **Arquiteta:** Sophie Pyxis

## Contexto

`stats.id` é o participante. Ligar esse campo a `matchid` devolvia linhas, então parecia certo.

## Decisão

Usar `validate='one_to_one'` no pandas e testar um jogador conhecido.

## Por que foi substituído

A checagem protegia a junção e nada mais. Partidas em que os dois lados venciam, em que um campeão estava nos dois lados ou em que um lugar aparecia duas vezes ainda passavam. As partidas descartadas não eram contadas.
