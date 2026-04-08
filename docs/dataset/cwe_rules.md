# CWE Eligibility Rules

This document specifies the rules used to determine whether a Common Weakness Enumeration (CWE) entry is eligible for CVE root-cause profiling. Although many CVEs are associated with one or more CWE identifiers, not all CWE entries are suitable for consistent and interpretable root-cause analysis. Extremely abstract entries, deprecated definitions, and CWEs discouraged by MITRE guidance can obscure the initiating defect rather than clarify it. CWE eligibility is evaluated before downstream CVE profiling.

## CWE Catalog and Eligibility Criteria

We use the official CWE List version 4.18, obtained in XML format from MITRE and parsed into structured objects using the `pydantic-cwe` Python package.

Eligibility is determined directly from catalog attributes. A CWE is retained if and only if it satisfies all of the following conditions:

- **Active definition.** CWEs marked *Deprecated* are excluded to avoid references to superseded or withdrawn definitions.
- **Allowed vulnerability mapping.** CWEs whose mapping notes specify a usage category other than *Allowed* or *Allowed-with-Review* are excluded, ensuring that retained CWEs are recommended by MITRE for vulnerability mapping.
- **Permitted abstraction level.** Only CWEs with abstraction level *Variant*, *Base*, or *Class* are retained. Compound, chain, and other composite abstractions are excluded because they conflate root causes with downstream manifestations.

## Handling of Multiple and Placeholder CWEs

A CVE may reference multiple CWE identifiers, including placeholder values such as *CWE-Other* or *CWE-noinfo*. CVEs with no associated CWE entries are treated as **incomplete** and excluded. For CVEs with one or more CWE identifiers, the CVE is retained if at least one referenced CWE satisfies the eligibility criteria above.

## Categorization and Filtering Outcome

Each retained CWE is mapped to MITRE’s *Comprehensive Categorization for Software Assurance Trends* view to support topic-level aggregation and comparison.

Applying the eligibility rules yields 837 eligible CWEs out of 969 total entries in the catalog. Category-level comparisons before and after filtering show that the rules primarily remove overly generic or discouraged entries while preserving the overall topical structure. Several categories — Comparison, Component Interaction, Incorrect Calculation, Protection Mechanism Failure, and Resource Control — experience no removals, while the largest reductions occur in Poor Coding Practices (141 -> 90), Resource Life Cycle Management (106 -> 92), and Access Control (155 -> 148).

![CWE Counts Before and After Filtering by Software Assurance Trends Categories](../../figures/cwe_categories_comparison.png)

*Figure: CWE counts before and after filtering by Software Assurance Trends categories.*

## Rule Summary

A CWE is eligible only if it:

- Is not marked *Deprecated*.
- Has mapping usage *Allowed* or *Allowed-with-Review*.
- Has abstraction level *Variant*, *Base*, or *Class*.

A CVE passes this stage only if it references at least one eligible CWE.