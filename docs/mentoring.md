**English** | [Português](pt-BR/mentoring.md)

# Mentoring guide

Read the README first. Answer alone, then compare with the notes.

## Senior engineer

1. **Two results tables use whole numbers as keys. How do you stop a wrong join?**
   A good answer names different types for the keys, a check that every key is known, and a count of refused rows. It says that a join without an error proves nothing.
2. **Accuracy is 70%. Is it good?**
   A good answer asks "compared with what?" twice: with a simple rule, and with the best possible value. It finds the ceiling in `ceilings()`.
3. **One champion won four of four games. What is its strength?**
   A good answer explains why the estimate would be infinite without a starting belief, and why the interval matters more than the number.
4. **Why does a draft and its mirror not add up to 100%?**
   A good answer names the side advantage, and says that a test with a wide tolerance can hide it.

## Principal engineer

1. **The pair model wins with a significant difference. Why not adopt it?**
   A good answer compares the gain with what is possible (about a tenth), with the cost of 870 numbers, and with the loss at small volumes. It also says what the refusal costs: intervals that are too short.
2. **The intervals hold the truth in 86% of the cases for popular champions, not in 95%. Find the cause.**
   A good answer changes one thing at a time: without pair effects the share is 97%. More data does not help, because the error is in the model and not in the sample.
3. **How would you evaluate with real matches?**
   A good answer keeps the time order, resamples players or days, and says that the same players return.
4. **What breaks with 170 champions and 100 million matches?**
   A good answer finds the square growth of the pairs and the memory of the draft table. It feeds a patch in blocks, since the evidence of blocks can be added.

## Principal architect

1. **A product team wants to show "win chance" during the draft. What do you ask first?**
   A good answer asks which decision the number supports, who is harmed by false certainty, and what the policy of the data owner allows.
2. **Who owns the assumptions of a simulation?**
   A good answer names an owner, a written record, and the rule that every score stands beside its ceiling.
3. **When do you stop this project?**
   A good answer uses the ceiling: most of the result is not in the draft. More modelling cannot change that, only other data can.
4. **What must be true before real data comes in?**
   A good answer covers rights and policy, personal data of players, reconciliation with the source, and an evaluation that respects time and players.

## The same idea in other repositories

Read the two decisions side by side. The idea is the same, and the reasons are not.

| Idea | Here | There |
|---|---|---|
| Refused rows are counted, not lost | [0004](adr/0004-typed-keys-and-counted-refusals.md) | [Beverage lakehouse: three destinations and independent counts](https://github.com/sophie-pyxis/case-beverage-sales-lakehouse/blob/main/docs/adr/0007-three-destinations.md) |
| A better score is not enough to adopt a model | [0007](adr/0007-no-pair-effects.md) | [Star rating: the language model stays optional](https://github.com/sophie-pyxis/case-review-rating-nlp/blob/main/docs/adr/0007-optional-language-model.md) |
| Say what invented data can prove | [0008](adr/0008-simulated-matches-only.md) | [Star rating: real reviews are the judge](https://github.com/sophie-pyxis/case-review-rating-nlp/blob/main/docs/adr/0006-real-reviews-as-judge.md) |

**Compare.** This study refuses the pair model and the star rating keeps the language model as an option. Which costs explain the two different answers?

Which level would each decision have in your company, and who would approve it? The [decision guide](https://github.com/sophie-pyxis/adr_hub/blob/main/docs/decision-guide.md) of ADR Hub helps you to answer.

The free course [Sopa Architecture Formation](https://sophie-pyxis.github.io/sopa-architecture-formation/#casos) lists the lessons that use this repository.
