# Quality Screening of Descriptions and Extraction of Vulnerability Entities

This document describes the screening and parsing steps applied to CVE descriptions to determine whether they provide sufficient and reliable manifestation cues for reconstructing bug–error–failure chains. The procedure combines lightweight linguistic quality checks with deterministic, pattern-based extraction rules, deliberately favoring precision and interpretability over coverage.

## Description Eligibility and Quality Screening

Each CVE is evaluated using its English-language description as reported in the NVD. Before extraction, descriptions are subjected to a sequence of exclusion checks designed to remove cases that are structurally ambiguous, linguistically unreliable, or underspecified.

First, descriptions that explicitly refer to multiple vulnerabilities, for example phrases such as *multiple buffer overflows* or *several vulnerabilities*, are excluded because they do not support a one-to-one mapping between a defect and its manifestation. This is detected using a targeted regular expression that matches pluralized vulnerability constructions while guarding against overly broad matches.

Second, only single-sentence descriptions are retained. Sentence segmentation is performed using NLTK’s standard sentence tokenizer, and descriptions containing more than one sentence are excluded to avoid cases where multiple failure modes, conditions, or impacts are conflated within the same entry.

Third, the remaining descriptions are filtered using a linguistic acceptability classifier based on a RoBERTa model fine-tuned on the CoLA benchmark (`roberta-base-CoLA`): <https://www.promptlayer.com/models/roberta-base-cola>. This classifier estimates the grammatical well-formedness of each sentence; descriptions with an acceptability score below the fixed threshold of \(0.5\) are discarded. This step acts as a pragmatic sanity check to remove malformed, truncated, or syntactically incoherent descriptions that would undermine rule-based parsing.

Descriptions passing all three checks are considered **compliant** and eligible for downstream extraction.

## Pattern Matching and Extraction Strategy

Eligible descriptions are processed using a deterministic pattern-matching pipeline implemented in the `cve-driller` library: <https://pypi.org/project/cve-driller/>

The extraction logic is based on a curated set of regular expressions designed to capture recurring linguistic templates observed in CVE descriptions. These patterns operationalize the vulnerability concept taxonomy introduced by [Evans et al.](http://cveproject.github.io/docs/content/key-details-phrasing.pdf) while adapting the terminology to this study’s setting, for example by renaming *vuln_type* to *weakness*.

Extraction is organized hierarchically, as shown below. Each description is first matched against a small set of generic entry patterns; successful matches trigger increasingly specific templates ordered from information-rich to minimal forms. This strategy maximizes the amount of structured information recovered when available, while still allowing partial extraction in cases where descriptions are concise but informative.

A description is considered **matched** if at least one extraction pattern applies.

![Hierarchical Regular Expression Extraction Strategy](../../figures/hierarchical_regex_extraction.png)

*Figure: Hierarchical regular expression extraction strategy.*

## Matches and Extracted Entities

When a match occurs, the extractor returns a structured record containing the subset of vulnerability concepts supported by the matched pattern. These may include *weakness*, *impact*, *component*, *attacker*, *vector*, and *configuration*.

All extraction rules are deterministic and rely on explicit capture groups within the regular expressions; no probabilistic inference or learned post-processing is applied.

Cases that match patterns but do not yield both *weakness* and *impact* entities are excluded, as they do not provide sufficient information to anchor both the error and failure stages of the chain. Applying this screening and extraction pipeline yields 924 matched descriptions from the compliant subset, of which 451 contain both weakness and impact entities and are retained for downstream analysis.

## Rule Summary

A description passes this stage only if it:

- Is written in English and taken from the NVD entry.
- Refers to a single vulnerability.
- Contains exactly one sentence.
- Has linguistic acceptability score \(\geq 0.5\).
- Matches at least one extraction pattern.
- Yields both *weakness* and *impact* entities.

Descriptions failing any of these checks are excluded from downstream analysis.