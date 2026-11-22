# Dated note 11 (2026-11-22): a check limited to languages SonarQube analyses (all RQs)

Written before any outcome has been computed or looked at. Adds one check to RQ1, RQ2 and RQ3. Main tests unchanged.

## What was found
A spot check during the scans (`telcoin-network`, ncloc 34 every month) led to a count of which code SonarQube
counted, by the project's main language (`ncloc_language_distribution` in `data/interim/study_scans.csv`; this is a
size field, not an outcome). SonarQube Community 25.4 counts the main code for TypeScript, JavaScript, Python, Java,
PHP, Kotlin and Go. It does not analyse Rust, C, C++, Julia, Dart, Shell or Nix, and it skips C# because C# needs a
build step our scan does not run. For those projects the outcomes come from side files (XML, CSS, scripts). About
a third of the scans so far are affected. He et al. used the same tool and list Rust among their languages, so they
likely had the same gap; it is not mentioned in the paper.

## Rule
- "Analysed" main languages: TypeScript, JavaScript, Python, Java, PHP, Kotlin, Go, Ruby, Scala. This list comes
  from what SonarQube Community 25.4 analyses without a build step, not from any result.
- The language of a matched group is the adopter's primary language used in matching (`matches.csv`); the adopter
  and its controls share it.
- The check re-runs each RQ's main test on the groups whose language is analysed. Weights (dated note 7) are
  recomputed on that subset. RQ3's merge rule and RQ2's 50-per-group rule apply to the subset as usual; if a rule
  fails, that check is reported as a description only.
- Counts of groups and projects kept and dropped, by language, are logged and reported.

## Reading
The main tests stay on all projects, as in He et al. If a result holds in the main test but not in this check,
the report says it may come from side files rather than main code. The gap is listed as a threat to validity.
