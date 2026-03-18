# Decision Rules

This document provides rules for resolving ambiguous cases during labeling.

---

## 1. Cause — Missing vs Incorrect

Use the patch to decide:

- **Missing** — the fix introduces a new check or action that was not present  
- **Incorrect** — the fix modifies or replaces an existing check or action  

Examples:

- Adding a new guard → Missing  
- Changing a condition or computation → Incorrect  

---

## 2. Operation — Selecting the correct action

When multiple operations appear in the patch:

> Select the operation that most directly explains the vulnerability described in the CVE.

### Core distinction (from Bugs Framework)

- **Validate** — checks whether input satisfies **syntactic or structural constraints**  
  *(e.g., format, length, presence, type)*

- **Verify** — checks whether input or state satisfies **semantic correctness or meaning**  
  *(e.g., return values, logical conditions, protocol/state assumptions)*

In short:

- **Validate = “Is this input well-formed?”**
- **Verify = “Is this value/state logically correct?”**

---

### Operational guidelines

Use the patch to identify what kind of check or action is being fixed:

- Checking input size, format, or bounds → **Validate**
- Checking return values, invariants, or correctness of results → **Verify**
- Computing sizes, indices, or memory allocation → **Calculate**

---

## 3. Error — selecting the correct category

When multiple CWEs or interpretations exist:

> Label the error based on the observed runtime behavior, not the upstream cause.

Guidelines:

- If exploitation results in memory/state issues → **State Corruption**
- If it results in injection or misinterpreted data → **Semantic Corruption**
- If it breaks access/control boundaries → **Authority Violation**

If CWE and observed behavior differ:

> Prefer the observed behavior.

### Mapping hints

Use these shortcuts when assigning labels:

- **buffer overflow / use-after-free / null dereference → State Corruption**
- **injection (SQL, command, template) → Semantic Corruption**
- **path traversal / file access issues → Authority Violation**

---

## 4. Failure — selecting a single outcome

When multiple consequences are described:

- Select the **most severe** outcome, or  
- If severity is unclear, select the **first enabled consequence**

Examples:

- information exposure → code execution → choose **Code Execution**
- crash only → **Denial of Service**

### Mapping hints

Use these shortcuts when assigning labels:

- **crash / hang → Denial of Service**
- **execute code → Code Execution**
- **read sensitive data → Information Exposure**
- **gain privileges → Elevation of Privilege**
- **modify data / files → Tampering**
- **bypass checks → Bypass**

---

## 5. Consistency rule

Ensure the labels form a coherent chain:

- **Cause + Operation** should explain the **Error**
- **Error** should lead to the **Failure**

If unsure:

- choose the best-supported interpretation
- document uncertainty in the comment fields

---

## Common Pitfalls

- Do not infer labels from intuition alone — always base them on the artifacts
- Do not confuse **Error** (what happens internally) with **Failure** (external outcome)
- Do not overinterpret the CVE — use it only for manifestation, not root cause
