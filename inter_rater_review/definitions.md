## Fields and Definitions

### Cause (root-cause behavior)

Describes **what is wrong in the code**.

- **Missing** — a required check or action is absent  
  *(e.g., no bounds check, no validation, no authorization check)*

- **Incorrect** — a check or action exists but is implemented wrongly  
  *(e.g., wrong condition, incomplete validation, incorrect calculation)*

---

### Operation (program action)

Describes **what the code is trying to do** at the point of the bug.

Select one:

- **Validate** — checking data syntax or structure (format, presence)
- **Sanitize** — modifying data to make it safe (escaping, filtering)
- **Verify** — checking semantic correctness (ranges, logical meaning, return values)
- **Declare** — defining variables, types, or structures
- **Calculate** — computing sizes, indices, or numeric values
- **Evaluate** — evaluating conditions or comparisons
- **Flow** — controlling execution (branching, error handling)

---

### Error (runtime deviation)

Describes **what goes wrong during execution**.

- **State Corruption** — memory or internal state becomes invalid  
  *(e.g., buffer overflow, use-after-free, null dereference)*

- **Authority Violation** — access control or resource boundaries are broken  
  *(e.g., path traversal, unauthorized file access)*

- **Semantic Corruption** — data is interpreted incorrectly across an interface  
  *(e.g., injection, deserialization issues)*

---

### Failure (observable outcome)

Describes **what the attacker achieves or what happens externally**.

- **Code Execution** — attacker executes arbitrary code or commands
- **Denial of Service** — crash, hang, or resource exhaustion
- **Information Exposure** — disclosure of sensitive data
- **Elevation of Privilege** — gain of higher privileges
- **Tampering** — unauthorized modification of data or system state
- **Bypass** — circumvention of protection mechanisms (e.g., authentication)

---