# Inter-rater Review Task

This folder contains the materials for an independent review of a subset of vulnerability reconstructions from the thesis study on profiling security bugs in open-source software.

## Purpose

The goal of this task is to assess whether vulnerability profiling can be applied consistently by a second reviewer using the same artifact-based evidence.

The reviewer is asked to independently analyze a subset of vulnerabilities and assign labels based on the provided materials and guidelines.

## Materials

This folder contains:

- `procedure.md` — step-by-step workflow for labeling
- `definitions.md` — definitions of all labels
- `decision_rules.md` — rules for resolving ambiguous cases
- `examples.md` — illustrative examples of labeling patterns
- `mapping_cheatsheet.md` — quick reference for error and failure mappings
- `thesis_profiling_excerpt.pdf` — excerpt from the thesis providing context
- `labels_template.csv` — template to record the assigned labels
- `cases/` — one subfolder per vulnerability case, each containing the artifacts needed for labeling

### Note on the thesis excerpt

The excerpt is **not required reading**, but it is recommended to:

- review the **worked example** to understand how labels are derived
- consult definitions or rationale if any labeling decision is unclear

The following sections are particularly relevant:

- *Reconstructing Bug–Error–Failure Chains in Open-Source Vulnerabilities*
- *Labeling framework for bug-centered profiling*

---

## Task

Analyze each vulnerability using the provided artifacts and assign labels following the defined procedure.

### Instructions

1. Read `procedure.md`
2. Refer to:
   - `definitions.md` for label meanings
   - `decision_rules.md` for disambiguation rules
   - `examples.md` for illustrative patterns
3. Optionally review `thesis_profiling_excerpt.pdf` (especially the example)
4. Open each case folder under `cases/`
5. Inspect the artifacts and record your results in `labels_template.csv`

## Case folder format

Each case folder contains the artifacts needed for labeling, typically:

- `cve.txt` — CVE description and identifiers
- `patch.diff` — vulnerability-fixing patch
- `crash.txt` — crash details (if available)
- `meta.txt` — optional contextual notes

## Output format

Record your labels in `labels_template.csv` using the following columns:

### Required fields
- `cve_id`
- `file_path`
- `line_number`
- `cause`
- `operation`
- `error`
- `failure`

### Optional (recommended for discussion)
- `cause_comment`
- `operation_comment`
- `error_comment`
- `failure_comment`
- `notes`

Comments can be used to briefly justify decisions or highlight uncertainty.

Do not modify the column names.

## Notes

- The task should be completed using only the provided artifacts and definitions.
- If a case is ambiguous, assign the label that best matches the available evidence.
- Use the comment fields to document uncertainty or alternative interpretations.
- Do not rely on external sources unless explicitly included in the case materials.
- If any artifact is missing, unclear, or inconsistent, please record it in the `notes` column or report it separately.