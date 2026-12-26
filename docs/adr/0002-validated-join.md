# 0002: Joins declare what they expect

**Status:** accepted | **Architect:** Sophie Pyxis

## Context

`stats.id` is the participant. Joining it to `matchid` returned rows, so it looked right.

## Decision

Use `validate='one_to_one'` and test a known player.

## Options refused

- Check by eye: that is how the error got in.

## Consequences

- A bad key now stops the run.
