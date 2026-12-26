**English** | [Português](../pt-BR/adr/0003-linear-signed-features.md)

# 0003: Blue is +1 and red is -1

**Status:** superseded by [0005](0005-dynamic-bradley-terry.md) | **Architect:** Sophie Pyxis

## Context

A model that sees two separate sides can give chances that do not add up to one.

## Decision

Use signed picks with logistic regression.

## Why it was replaced

The signed picks stay. The promise "swapping the teams swaps the answer" was wrong. The model had a hidden constant, which is the advantage of the blue side. With a clear advantage, a draft and its mirror added up to 1.19 in the review. The penalty was a library default that nobody had chosen, and no strength had an interval.
