**English** | [Português](../pt-BR/adr/0002-validated-join.md)

# 0002: Joins declare what they expect

**Status:** superseded by [0004](0004-typed-keys-and-counted-refusals.md) | **Architect:** Sophie Pyxis

## Context

`stats.id` is the participant. Joining it to `matchid` returned rows, so it looked right.

## Decision

Use `validate='one_to_one'` in pandas and test a known player.

## Why it was replaced

The check protected the join and nothing else. Matches where both sides won, where one champion sat on both sides, or where a seat appeared twice still passed. Dropped matches were not counted.
