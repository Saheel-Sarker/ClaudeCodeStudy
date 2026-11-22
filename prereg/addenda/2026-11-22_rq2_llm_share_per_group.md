# Dated note 15 (2026-11-22): RQ2 always reports the LLM's Yes share in each size group

Written before any RQ2 outcome has been computed or looked at. Adds one item to the RQ2 minimum in dated note 14.

## What was seen when writing
The first round of LLM labels (151 main-sample adopters; `data/llm_labels/`, `pipeline/llm_labels.py`) and instruction
sizes. On those, the share rated Yes was 49% (small third), 74% (medium) and 90% (large). Labels and sizes are not
outcomes; no warnings, complexity, commits or lines-added value has been computed for any Claude Code repository.

## Added to the RQ2 minimum (dated note 14)
- For each size third (small, medium, large), the share of adopters the LLM rated Yes, with the number labelled, computed
  on the final RQ2 sample (`rq2_setup.csv`, items "share rated Yes by the LLM"). Reported in the RQ2 setup, whatever it
  shows, next to the hand-check agreement.

## Why
It says what the size groups mean in content terms before any result: whether "large vs small" separates files that
give quality instructions from files that do not. It answers the main objection to size as the RQ2 measure.
If the LLM labels are not finished for the final sample by the analysis run, the shares are reported on the adopters
that were labelled, with that number stated.
