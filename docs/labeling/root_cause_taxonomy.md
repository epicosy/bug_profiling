# Root-Cause Bug Taxonomy (Cause × Operation) and Patch Evidence

This document defines the labeling scheme and patch-handling rules used to assign a root cause to each vulnerability. 
The scheme adopts categories primarily from [NIST’s Bugs Framework](https://pages.nist.gov/BF/), supplemented by CWE terminology, and characterizes each bug as a compact *Cause × Operation* pair, for example *Missing Validate* or *Incorrect Evaluate*. The goal is not to introduce a new taxonomy, but to normalize diverse fixes into a consistent and comparable representation grounded in established frameworks. Because labels are derived from code changes, this document also specifies how patches are selected and reduced to the specific code change used for labeling.

## Bug Cause

The bug cause is classified with two mutually exclusive qualifiers: **Missing** and **Incorrect**. This distinction is derived from [MITRE’s CWE glossary](https://cwe.mitre.org/documents/glossary/index.html), which separates behaviors that are not attempted at all from those that are attempted but implemented incorrectly. In CWE terminology, *Improper* is a broad term that can subsume both *Missing* and *Incorrect*, while *Insufficient* captures a graded form of incorrectness.

For the purposes of bug normalization, these notions are reduced to a binary distinction:

- **Missing** denotes cases where the developer does not attempt the relevant behavior at all, for example no bounds check, no authorization check, or no validation logic.
- **Incorrect** denotes cases where the behavior is present but flawed, for example incomplete validation, an incorrect condition, a wrong calculation, or unsafe API usage.

This reduction avoids ambiguity introduced by context-dependent notions of sufficiency while preserving the core distinction needed for cross-case comparison.

## Operation Categories

To characterize what program action is missing or incorrect, each case is assigned a single *operation* label identifying the minimal code-level action whose omission or misimplementation enables the vulnerability.

The taxonomy is grounded primarily in [NIST’s Bugs Framework](https://pages.nist.gov/BF/), which defines security bugs in terms of execution-phase operations. In this work, these operations are interpreted at the code level by identifying the concrete program action, such as checking, calculating, or allocating, that realizes the corresponding behavior in the implementation. When the operation is not directly observable in the vulnerable code, for example when it is implicit in assumptions or only becomes explicit in the fix, CWE terminology is used to establish alignment by selecting the closest weakness class and mapping it to the corresponding Bugs Framework operation. A CWE is recorded for each case, both for consistency and to support this alignment when needed.

The operation categories used in this study include:

- **Validate**: checking data syntax or structure, for example format or presence of required elements.
- **Sanitize**: modifying data to make it safe or well-formed, for example escaping or filtering.
- **Verify**: checking data semantics or meaning, for example value ranges or logical consistency.
- **Declare**: specifying names, types, or constraints of variables, functions, or data structures.
- **Calculate**: computing numeric, pointer, or string results.
- **Evaluate**: evaluating boolean conditions or comparisons.
- **Flow**: managing control flow to prevent unintended execution paths.

Each bug is labeled with exactly one cause label and one operation label, yielding a compact *Cause × Operation* representation, for example *Missing Validate* or *Incorrect Evaluate*.

## Aggregation into Higher-Level Categories

For higher-level synthesis, individual operation labels are further grouped according to the models defined in [NIST’s Bugs Framework](https://pages.nist.gov/BF/).

- **Data Check** groups **Validate**, **Sanitize**, and **Verify**, corresponding to the [Bugs Framework Input/Output model](https://pages.nist.gov/BF/info/bf-bugs-models/bf-input-output-check-bugs-model/). This grouping captures checking operations that enforce correct sequencing of data handling, for example validating and sanitizing input before use.
- **Data Type** groups **Declare**, **Evaluate**, and **Calculate**, corresponding to the [Bugs Framework Data Type model](https://pages.nist.gov/BF/info/bf-bugs-models/bf-data-type-bugs-model/). This grouping captures declaration and computation semantics related to temporal type safety, for example preventing wrap-around through correct type specification.

These higher-level categories are used for aggregation only and do not replace the underlying *Cause × Operation* label.
Readers are referred to the official [Bugs Framework documentation](https://pages.nist.gov/BF/) for full model definitions and formalization details.

## Decision Boundaries and Disambiguation

When multiple operations appear in a fix, the operation that most directly explains the manifestation described in the CVE is selected.

For example:

- Adding a conditional guard that enforces an input constraint is labeled **Validate** rather than **Flow**, unless the vulnerability arises specifically from an unintended execution path.
- Patches that combine declaration changes with downstream checks are labeled according to the operation whose absence or mistake made the exploit possible.

The goal is to select the minimal code-level action that best explains how the bug enabled the reported manifestation.

## Selecting Patch Evidence

Bug labeling is anchored in patch artifacts. References in NVD records may point to issues, pull requests, release notes, or multiple commits. For each CVE, *the fix* is identified as the commit, or the most relevant commit within a pull request, that best explains the vulnerability described.

Concretely, this is the change that introduces, corrects, or enforces the behavior implicated by the description, such as adding a missing check on the affected input or correcting an erroneous condition. Surrounding refactors are ignored unless they are directly tied to the bug.

If validation or enforcement logic is moved into a helper function or relocated across files as part of the fix, the most direct path to the bug is followed: typically the vulnerable file when identifiable, otherwise the nearest call site whose change enforces the missing or corrected behavior. Multi-commit fixes are reduced to the commit that introduces the decisive behavioral change.

## Labeling Protocol and Consistency Notes

Bug labeling was performed manually using a fixed protocol:

1. Read the CVE description to identify the manifestation.
2. Inspect the selected patch diff to identify the security change that addresses the bug.
3. Assign a single cause label and operation label using the decision boundaries above.

Ambiguous cases were resolved through written disambiguation notes and revisited during consistency checks. Periodic spot reviews were conducted to ensure stable interpretation of operation boundaries and consistent treatment of refactors, helper extraction, and partial fixes.