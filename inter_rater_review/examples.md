# Examples

This document provides small examples showing how labels are derived from patch changes.

Each example focuses on:

- **Cause**
- **Operation**

These correspond to the root-cause classification based on patch evidence.

For a complete end-to-end example (including Error and Failure), see the thesis excerpt (`thesis_profiling_excerpt.pdf`).

---

## Example 1 — Missing check

```c
// added check
if (ptr == NULL) {
    return ERROR;
}
```

### Labels:
- Cause: Missing
- Operation: Verify

### Explanation:
A required check was not present and is introduced by the fix.

## Example 2 — Incorrect condition

```c
if (!rv) →  if (rv < 0)
```

### Labels:
- Cause: Incorrect
- Operation: Verify

### Explanation:
The check exists but is implemented with the wrong condition.


## Example 3 — Incorrect size computation
```c
char buf[64]        →        char *buf = malloc(strlen(input));
```

### Labels:
- Cause: Incorrect
- Operation: Calculate

### Explanation:
The code uses a fixed size instead of computing the correct size.

