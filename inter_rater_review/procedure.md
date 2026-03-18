# Labeling Procedure

## Overview

This task consists of labeling vulnerabilities using four fields:

- **Cause**
- **Operation**
- **Error**
- **Failure**

Each case includes:
- a **patch diff**
- a **CVE description**
- optional **crash information**

Your goal is to reconstruct the **bug → error → failure chain**, focusing on the **root cause bug in the original code**.  
The patch is only used as evidence to infer what was wrong.

---

## Procedure

### Step 1 — Identify Error and Failure (from CVE)

From the CVE description:

- **Error** ← the observed runtime issue (e.g., buffer overflow, use-after-free)
- **Failure** ← the externally observable impact (e.g., crash, code execution, data leak)

If crash data is available:
- use it to confirm or refine these labels

---

### Step 2 — Locate and understand the bug (from patch)

The patch may span multiple files. Your first task is to locate the **relevant bug**.

#### 2.1 Select location

- Identify the file containing the **core fix**
- Extract:
  - `file_path` (from diff header)
  - `line_number` — line of the buggy code, based on the diff context (use the line corresponding to the removed or modified code, `-`)
- Focus on the **buggy code**, typically shown as removed lines (`-`) in the diff

If multiple candidates exist, choose the one that best represents the **root cause**.

#### 2.2 Infer the bug

Determine:

- what was wrong in the original code
- what was missing or incorrect (e.g., check, validation, bounds)
- how this leads to the vulnerability

---

### Step 3 — Assign Cause and Operation

Based on the bug identified in Step 2:

- **Cause** — what is wrong in the code
- **Operation** — what the code is doing when the bug occurs

Use:
- `definitions.md`
- `decision_rules.md`
- `examples.md`

Select exactly **one label per field**.

---

### Step 4 — Sanity check

Ensure consistency:

- **Cause + Operation** should plausibly explain the **Error**
- **Error** should lead to the **Failure**

Also verify:
- selected `file_path:line_number` corresponds to the bug location

---

### Step 5 — Record results

Fill in:

- `cve_id`
- `file_path`
- `line_number`
- `cause`
- `operation`
- `error`
- `failure`

Optional:
- use comment fields to explain uncertainty or assumptions

---

## Notes (quick reference)

- Label the **bug**, not the fix
- Use the patch to infer what was wrong
- Do not label based on the added (`+`) code alone — always infer the bug from what was changed
- Prefer `-` lines (buggy code) over `+` lines
- If multiple files are changed, pick the **root cause location**
- If multiple lines apply, choose the **most representative one**
- `line_number` should refer to the **buggy (pre-fix) code** when possible
- One label per field, using only the provided definitions