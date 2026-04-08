# CVSSv3 Low-Contingency and Failure-Boundary Filters

This document specifies the CVSSv3 constraints used to identify vulnerabilities whose activation depends on few external contingencies and whose failure effects remain well-bounded and comparable. Together, these filters operationalize a restricted execution and failure model by selecting CVEs that are remotely reachable, input-driven, independent of user actions and privileges, confined to a single authorization scope, and characterized by a consistent impact regime.

## CVSSv3 Constraints and Operational Rationale

For each CVE with a valid and internally consistent CVSSv3 assessment (see [CVSSv3 inconsistency score](cvss_inconsistency_score.md)), we apply the constraints below. Failure to satisfy any single condition disqualifies the CVE.

| Metric | Required value | Operational rationale |
|---|---|---|
| Attack Vector (AV) | `NETWORK` | Ensures remote reachability without reliance on local access or physical proximity. |
| User Interaction (UI) | `NONE` | Removes dependencies on user behavior, enabling purely input-driven triggering. |
| Privileges Required (PR) | `NONE` | Avoids assumptions about privileged execution contexts. |
| Attack Complexity (AC) | `LOW` | Excludes vulnerabilities requiring rare timing, races, or complex environmental setup. |
| Scope (S) | `UNCHANGED` | Constrains consequences to the same authorization scope as the vulnerable component, preserving a self-contained failure boundary. |
| Base Severity | `CRITICAL` | Normalizes the corpus to a consistent impact regime, avoiding qualitative mixing of severity levels. |

## Rule Summary

A CVE passes this stage only if its valid CVSSv3 assessment satisfies all of the following:

- Attack Vector = `NETWORK`
- User Interaction = `NONE`
- Privileges Required = `NONE`
- Attack Complexity = `LOW`
- Scope = `UNCHANGED`
- Base Severity = `CRITICAL`