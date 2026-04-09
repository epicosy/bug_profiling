# Error Taxonomy and CWE Mapping

This document defines the error taxonomy used to label the manifestation side of reconstructed vulnerability chains and documents how Common Weakness Enumeration (CWE) identifiers are mapped into normalized error categories. The objective is to abstract heterogeneous CWE assignments into a small set of error labels that characterize the runtime semantic deviation induced by a bug, enabling consistent cross-case comparison across heterogeneous vulnerabilities.

## Conceptual Basis

The taxonomy is grounded in classical dependability and security theory, in which system behavior is analyzed through the fault–error–failure chain. In this model, a *fault* or defect is a static cause, an *error* is a deviation of system state or behavior at runtime, and a *failure* is an externally observable deviation of delivered service. This taxonomy explicitly targets the *error* level.

Its design is informed by three complementary perspectives:

- [Dependability theory](https://ieeexplore.ieee.org/document/1335465) formalizes errors as corrupted or inconsistent system states that may lead to failures.
- [Bazaz and Arthur taxonomy](https://ieeexplore.ieee.org/document/4076705) emphasize violations of constraints associated with system resources and execution assumptions.
- [MITRE’s vulnerability theory](https://cwe.mitre.org/documents/vulnerability_theory/intro.html) and [CWE guidance](https://cwe.mitre.org/documents/cwe_usage/guidance.html) distinguish root causes, affected resources, and observable manifestations.

Together, these perspectives motivate a manifestation-side taxonomy that captures how system semantics deviate at runtime, independently of the specific bug that triggered the deviation.

## Runtime Abstraction

At runtime, a software component, such as a process, service, or module, is abstracted as follows ([grounded in a process/object model of computation](https://ieeexplore.ieee.org/document/4076705)):

- An **internal state**, comprising memory, variables, control state, and invariants.
- A set of **interfaces** through which the component exchanges data with its environment, such as APIs, parsers, IPC, or network inputs and outputs.
- A set of **external resources** that the component accesses or controls through those interfaces, such as files, databases, devices, interpreters, or other processes.

Within this abstraction, an **error** is defined as a deviation of the component’s runtime semantics from its intended specification, affecting either its internal state, its authority over external resources, or the semantic integrity of information exchanged across interfaces.

## Minimal Semantic Core of Error Deviations

From this model, we derive a minimal, non-overlapping set of error categories. Each category corresponds to a distinct class of runtime semantic deviation:

- **State Corruption**: violation of the integrity of the component’s internal state, whereby values, control state, or invariants become incorrect or inconsistent.
- **Authority Violation**: breach of authority or access boundaries governing the component’s interaction with external resources, enabling unauthorized access, modification, or control.
- **Semantic Corruption**: corruption of the semantic structure or meaning of data crossing a software interface, such that information is interpreted in an unintended domain, for example when data is interpreted as code, commands, or structure despite correct interpreter behavior.

These categories operate strictly at the error level. They describe what deviates at runtime, not the underlying bug, exploit technique, or failure impact.

## CWE-to-Error Mapping

Each CVE is assigned a single error label by mapping a selected primary CWE to one of the semantic deviation categories above. 
The table below summarizes the representative CWE-to-error mappings used in this study.

| CWE ID | CWE Name | Error Category |
|---:|---|---|
| 78 | OS Command Injection | Semantic Corruption |
| 89 | SQL Injection | Semantic Corruption |
| 94 | Code Injection | Semantic Corruption |
| 116 | Improper Encoding or Escaping of Output | Semantic Corruption |
| 502 | Deserialization of Untrusted Data | Semantic Corruption |
| 1321 | Prototype Pollution | Semantic Corruption |
| 1336 | Template Injection | Semantic Corruption |
| 22 | Path Traversal | Authority Violation |
| 434 | Unrestricted File Upload | Authority Violation |
| 611 | XML External Entity Reference | Authority Violation |
| 120 | Buffer Overflow | State Corruption |
| 416 | Use After Free | State Corruption |
| 476 | NULL Pointer Dereference | State Corruption |
| 787 | Out-of-bounds Write | State Corruption |
| 190 | Integer Overflow or Wraparound | State Corruption |
| 191 | Integer Underflow | State Corruption |
| 704 | Incorrect Type Conversion or Cast | State Corruption |

Injection-related CWEs are mapped to **Semantic Corruption** because exploitation corrupts the semantic structure of data exchanged across interfaces, causing it to be interpreted in an unintended domain. CWE-116 explicitly captures this notion by noting that the intended structure of a message is not preserved. Deserialization flaws and prototype pollution are likewise mapped to **Semantic Corruption**, as they corrupt object or execution semantics rather than internal memory state.

Resource-access CWEs such as path traversal, unrestricted file upload, and XML external entity resolution are mapped to **Authority Violation**, as the runtime deviation consists in breaching authority boundaries between the component and protected external resources.

Memory- and arithmetic-related CWEs are mapped to **State Corruption**, as exploitation produces an invalid or inconsistent internal state, including corrupted memory, invalid pointers, or incorrect numeric values. While some numeric defects may later enable other deviations, such as out-of-bounds writes, the error label reflects the observed runtime manifestation.

## Primary CWE Selection Rule

When multiple CWEs are listed for a CVE, a single **primary CWE** is selected to anchor error labeling. Selection is guided by the weakness described in the CVE text and the reported runtime behavior.

When the nominal CWE reflects an upstream cause but exploitation produces a different concrete manifestation, for example an integer overflow leading to a heap out-of-bounds write detected by AddressSanitizer, the error is labeled according to the observed semantic deviation. This keeps the labeling aligned with the fault–error–failure model and with the manifestation-side objective of the taxonomy.

## Protocol

Error labeling follows a fixed protocol:

1. Identify candidate CWEs from NVD metadata.
2. Analyze the CVE description to determine the runtime deviation.
3. Inspect contextual evidence when needed to resolve ambiguity.
4. Assign a single semantic error category from the taxonomy above.