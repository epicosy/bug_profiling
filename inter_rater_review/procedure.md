# Labeling Guidelines

## Overview

This task consists of labeling vulnerabilities using four fields:

- **Cause**
- **Operation**
- **Error**
- **Failure**

Each vulnerability is provided with a **patch diff**, a **CVE description**, and optionally **crash information**.

Your goal is to determine these labels based on the provided evidence.

---

## General Procedure

For each vulnerability, reconstruct a bug–error–failure chain using the provided artifacts.

### Step 1 — Extract manifestation (CVE description)

Read the CVE description and identify:

- **Weakness** — the type of issue (e.g., buffer overflow, use-after-free, injection)
- **Impact** — what the vulnerability enables (e.g., execute code, crash, data leak)

Assign:

- **Error** ← from the weakness  
- **Failure** ← from the impact  

### Crash information (if available)

Use crash information to confirm or refine the labels:

- error type (e.g., heap-use-after-free) → confirms **Error**
- observed outcome (e.g., crash) → confirms **Failure**

---

### Step 2 — Inspect the patch (root cause)

Inspect the patch diff to understand what was changed in the code.

Focus on:

- the condition, check, or computation that was modified
- the affected function and code location
- how the fix changes control flow or data handling

Identify:

- what behavior in the original code is being corrected
- where in the code the change is applied

---

### Step 3 — Classify the bug (Cause and Operation)

Using the patch inspection from Step 2, assign:

- **Cause** — what is wrong in the code
- **Operation** — what kind of action the code is performing

Refer to:

- `definitions.md` for label meanings  
- `decision_rules.md` for selection rules and disambiguation  
- `examples.md` for recurring patterns  

Select exactly one value for **Cause** and **Operation** based on the patch evidence.

---

### Step 4 — Consistency check

Ensure the labels form a coherent chain:

- **Cause + Operation** should plausibly explain the **Error**
- **Failure** should match the impact described in the CVE (and crash, if available)

---

### Step 5 — Record labels

Record the final labels in the output file.

- Assign exactly one value for each field:
  - Cause
  - Operation
  - Error
  - Failure

- Use the comment fields to document:
  - uncertainty
  - alternative interpretations
  - missing or unclear evidence

---

## Notes

- Assign exactly **one label per field**
- Use the **provided definitions only**
- If unsure, choose the **closest matching label**
- Use the comment fields in the CSV to explain uncertainty

---
