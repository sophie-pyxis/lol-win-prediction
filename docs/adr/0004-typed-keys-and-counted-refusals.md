**English** | [Português](../pt-BR/adr/0004-typed-keys-and-counted-refusals.md)

# 0004: Typed keys and counted refusals

**Status:** accepted, supersedes [0002](0002-validated-join.md) | **Architect:** Sophie Pyxis

## Context

Player keys and match keys are both whole numbers. A wrong join runs and gives plausible rows. Version 1 also accepted impossible matches and dropped others in silence.

## Decision

- `MatchId` and `ParticipantId` are different types. mypy refuses one in place of the other.
- Wrong keys stop the run with `JoinError`.
- A single bad match is refused and counted by reason. The counts stand beside the results.

## Options refused

- pandas `merge(validate=...)`: it checks one join and brings a large dependency for one operation.
- Database constraints: right for a service with stored data. Here the tables live for a few seconds.
- Repairing bad matches: a guessed result is worse than a missing one.

## Consequences

- One dependency fewer.
- The join is a Python loop. For millions of matches a database should do it, with the same rules.

## Time to change

When the raw tables no longer fit in memory, or when a second program needs the clean matches.
