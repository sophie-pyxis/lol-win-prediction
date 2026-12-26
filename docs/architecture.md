# Architecture: Win prediction from League of Legends line-ups

## Who reads what

Organised as ISO/IEC/IEEE 42010 suggests: a reader, their concern and the view that answers it.

| Reader | Concern | View |
|---|---|---|
| Player | How much does the line-up matter? | Better than a coin? |
| Data engineer | Which key joins what? | The error in one picture |
| Data scientist | Why a linear model? | From two line-ups to a chance |



## Quality attributes

Names from ISO/IEC 25010. An attribute without evidence is a wish.

| Attribute | How the design gives it | Evidence |
|---|---|---|
| Functional correctness | Checked joins | `test_the_join_uses_the_participant` |
| Reliability | Incomplete matches are dropped | `test_incomplete_matches_are_dropped` |
| Usability | Impossible line-ups get a clear error | `test_impossible_line_ups_are_refused` |

## Where it sits in an enterprise method

| Document | TOGAF ADM phase |
|---|---|
| README, *In one minute* | A, Architecture Vision |
| Views above | B, C and D, Business, Information Systems and Technology |
| Decision records | E, Opportunities and Solutions |
| CI and tests | G, Implementation Governance |

