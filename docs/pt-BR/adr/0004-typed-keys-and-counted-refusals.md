[English](../../adr/0004-typed-keys-and-counted-refusals.md) | **Português**

# 0004: Chaves tipadas e recusas contadas

**Status:** aceito, substitui o [0002](0002-validated-join.md) | **Arquiteta:** Sophie Pyxis

## Contexto

Chaves de jogador e de partida são números inteiros. Uma junção errada roda e dá linhas plausíveis. A versão 1 também aceitava partidas impossíveis e descartava outras em silêncio.

## Decisão

- `MatchId` e `ParticipantId` são tipos diferentes. O mypy recusa um no lugar do outro.
- Chaves erradas param a execução com `JoinError`.
- Uma partida ruim é recusada e contada por motivo. As contagens ficam ao lado dos resultados.

## Opções recusadas

- `merge(validate=...)` do pandas: checa uma junção e traz uma dependência grande para uma operação.
- Restrições no banco de dados: certas para um serviço com dados guardados. Aqui as tabelas vivem alguns segundos.
- Consertar partidas ruins: um resultado adivinhado é pior que um ausente.

## Consequências

- Uma dependência a menos.
- A junção é um laço em Python. Para milhões de partidas, um banco de dados deve fazê-la, com as mesmas regras.

## Hora de mudar

Quando as tabelas brutas não couberem mais na memória, ou quando outro programa precisar das partidas limpas.
