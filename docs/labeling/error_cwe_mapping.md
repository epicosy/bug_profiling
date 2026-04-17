# Error Taxonomy and CWE Mapping

This document defines the error taxonomy used to label the manifestation side of reconstructed vulnerability chains and documents how Common Weakness Enumeration (CWE) identifiers are mapped into normalized error categories. The objective is to abstract heterogeneous CWE assignments into a small set of error labels that characterize the runtime semantic deviation induced by a bug, enabling consistent cross-case comparison across heterogeneous vulnerabilities.

## Conceptual Basis

The taxonomy is grounded in classical dependability and security theory, in which system behavior is analyzed through the fault–error–failure chain. In this model, a *fault* or defect is a static cause, an *error* is a deviation of system state or behavior at runtime, and a *failure* is an externally observable deviation of delivered service. This taxonomy explicitly targets the *error* level.

Its design draws on three complementary perspectives:

- [Dependability theory](https://ieeexplore.ieee.org/document/1335465), which characterizes errors as invalid or inconsistent runtime states that may lead to failure.
- [Bazaz and Arthur’s process/object model](https://ieeexplore.ieee.org/document/4076705), which explains vulnerabilities in terms of software processes interacting with computational resources under resource-imposed constraints and process-side assumptions.
- [MITRE’s vulnerability theory](https://cwe.mitre.org/documents/vulnerability_theory/intro.html) and [CWE guidance](https://cwe.mitre.org/documents/cwe_usage/guidance.html), which distinguish root causes, affected resources, and observable manifestations.

This taxonomy inherits Bazaz and Arthur’s process/resource abstraction but changes the classification target. Whereas Bazaz and Arthur classify *vulnerabilities* as violable constraints and assumptions associated with resources, this taxonomy classifies the *runtime error manifestations* that arise when such vulnerabilities are exercised. Its purpose is therefore not to explain why a process is vulnerable, but to normalize how its semantics deviate at runtime.

## Runtime Abstraction

Following Bazaz and Arthur’s process/object model of computation, a software application at runtime is viewed as an executing **process** that accepts input, performs operations, and produces output while using computational resources through the operating system interface. In their model, the main resource classes are **main memory**, **input/output (I/O)**, and, more peripherally for our purposes, **cryptographic resources**.

For the purposes of error analysis, we restate this process/resource view in a form that makes the manifestation side explicit:

- An **internal state**, corresponding primarily to Bazaz and Arthur’s **main memory** resource, comprising the process state held in memory, including stored values, control state, and execution invariants.
- A set of **interfaces**, corresponding to the process’s use of **I/O** to receive input and produce output, through which data enters and leaves the component.
- A set of **external resources**, also derived from their **I/O** view of process interaction with the environment, comprising resources the process accesses via those interfaces, such as files, databases, devices, interpreters, or peer services.

This restatement does not change Bazaz and Arthur’s underlying abstraction; it makes explicit, for error analysis purposes, the distinction between the process’s internal operating state and the two main ways it interacts with its environment: exchanging information across interfaces and acting upon external resources. Cryptographic resources remain part of the original model, but are not a primary focus of the present taxonomy.

Bazaz and Arthur use this abstraction to characterize *vulnerabilities* as violable resource constraints and assumptions. Here, the same abstraction is applied at the *error* level: rather than classifying the violated constraint or assumption itself, we classify the runtime semantic deviation that results when a vulnerable condition is exercised.

## Minimal Semantic Core of Error Deviations

From this process/resource abstraction, reinterpreted at the error level, we derive a minimal, non-overlapping set of categories:

- **State Corruption**: violation of the integrity of the component’s internal state, whereby stored values, control state, or invariants become incorrect, inconsistent, or unsafe.
- **Authority Violation**: breach of the authority boundaries governing the component’s interaction with external resources, enabling unauthorized access, modification, disclosure, or control.
- **Semantic Corruption**: corruption of the intended meaning or structure of data crossing a software interface, such that the receiving component interprets the data in an unintended domain, for example as code, commands, object structure, or control input.

These categories operate strictly at the error level. They describe the semantic form of the runtime deviation itself, not the underlying defect, the violated resource constraint, the exploit mechanism, or the externally observed failure.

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