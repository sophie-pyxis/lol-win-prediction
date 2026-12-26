**English** | [Português](../pt-BR/adr/0001-one-row-per-match.md)

# 0001: One row per match

**Status:** accepted, confirmed in version 2 | **Architects:** Mário Vasconcelos and Sophie Pyxis

## Context

With one row per player, the ten rows of a match fell on both sides of the split. The model saw the answer of the test.

## Decision

Build one row per match. The result belongs to the match, not to the player.

## Options refused

- One row per player with a grouped split. It is valid, but it answers another question: how a player performs.

## Consequences

- Ten times fewer rows, and an honest count of independent facts.
- The order of the matches still matters. Version 1 shuffled them; see [0006](0006-time-order-and-proper-scores.md).

## Time to change

When the question is about players and not about drafts.

## Source

Kaufman, Rosset, Perlich and Stitelman (2012), in the [list of sources](../references.md).
