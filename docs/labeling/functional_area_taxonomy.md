# Functional Area Taxonomy for Labeling Vulnerable Software Components

This document defines the functional-area taxonomy used to label vulnerable components in the dataset. The objective is to characterize which application features or subsystems are repeatedly implicated by vulnerabilities, enabling susceptibility analysis across software types such as Web App, Library, Client, Server, Extension, and Utility (see [Software Type Taxonomy](software_type_taxonomy.md)).

## CWE Anchor Definition

[CWE defines](https://cwe.mitre.org/documents/schema) `Functional_Area` as the functional area of the software in which a weakness is most likely to occur; a single CWE entry may include multiple functional areas. This study uses CWE functional areas as a controlled vocabulary for application-level subsystem labels, while preserving CWE’s intent that the value indicates where weaknesses tend to appear.

## Deriving the Value Set

Rather than relying on an informal or ad hoc enumeration, functional-area values were obtained programmatically by parsing the official CWE XML distribution and extracting the distinct strings used in `Functional_Area` elements across all CWE entries. This follows [CWE’s published schema](https://cwe.mitre.org/documents/schema) and vocabulary, including the special value `Functional-Area-Independent` for weaknesses not limited to a small set of functional areas.

## Labeling Principle

Functional-area labels are assigned from the bug location identified through the vulnerability-fixing patch and the defective code region that enables the vulnerable execution path. The CVE’s CWE label is not used to infer functional area, because it often describes the manifestation or error rather than the subsystem containing the enabling bug.

## Taxonomy Used in This Study

The table below lists the functional-area labels used in this study.

| Functional Area | Description | Examples |
|---|---|---|
| **Authentication** | Code responsible for identity verification and login or token-issuance flows. | Credential checks; authentication middleware or hooks; token issuance endpoints. |
| **Security Enforcement** | Code that enforces security policy by gating privileged actions or applying mandatory checks. | Authorization checks; sandbox guards; security filters or wrappers. |
| **String Processing** | Code that parses, normalizes, or interprets text into structure across trust boundaries. | Encoding or decoding; normalization; templating; XML or JSON parsing; key-path splitting. |
| **Number Processing** | Code in which numeric semantics affect safety-critical bounds, indices, sizes, or allocations. | Integer overflow or underflow; casts; size computations; array indices; length checks. |
| **File Processing** | Code that handles filesystem paths, file formats, and file-boundary behavior. | Path handling; archive extraction; upload or download handling; symlink or junction issues; permissions at the file boundary. |
| **Networking** | Code implementing network I/O, protocol parsing or framing, and protocol state handling. | Socket or protocol handlers; message framing; request or response parsing at the protocol layer. |
| **Resource Management** | Code governing memory-safety properties and structured resource access. | Buffer sizing; bounds checks; object lifetime or ownership; use-after-free and overflow surfaces; DOM tree traversal; database record retrieval; resource lookup. |
| **Logging** | Code that generates or processes diagnostic or audit records and related telemetry. | Audit events; diagnostic logs; log injection; sensitive data in logs. |
| **Error Handling** | Code that governs failure-mode behavior and error-driven control or data flow. | Exception paths; unsafe fallbacks; ignored error returns; cleanup inconsistencies. |
| **Program Invocation** | Code that launches external programs or interpreters or executes embedded scripts. | Command construction; argument quoting; environment inheritance; search-path use; script runner calls. |

For this study, software functional area is operationalized as the application-level feature or subsystem in which the bug resides, as identified from the vulnerability-fixing patch and the corresponding defective code region.

## Out-of-Scope Values

Some CWE functional-area values are treated as out of scope because the dataset is restricted to open-source application software and excludes operating-system and hardware or firmware concerns.

In particular:

- `Power` and `Clock` typically correspond to platform-level power-management and timing concerns, which rarely define stable application feature boundaries in this dataset.
- `Signals` commonly denotes OS-level asynchronous notification or interrupt mechanisms, which fall outside the study scope.

In addition, several application-level functional areas were removed from the target label set because they did not occur in the analyzed dataset:

- `Session Management`
- `Interprocess Communication`
- `Counters`
- `Cryptography`
- `Dependency/Library Integration`

To preserve labeling precision and reduce class sparsity, only functional areas observed in the dataset are retained as target labels. Removed values can be reintroduced in future samples if explicit activation criteria are met.

## Terminology Refinement

This study uses CWE functional-area values as a controlled vocabulary anchor, but three labels are refined in presentation to better match patch-based root-cause code-region labeling in open-source application software.

- `Code Libraries` is rendered as **Dependency/Library Integration** to emphasize that the label applies to the vulnerable project’s integration layer, such as calls, wrappers, loaders, or bindings, rather than to the entire upstream library.
- `Protection Mechanism` is rendered as **Security Enforcement** to emphasize enforcement points such as guards, checks, filters, and policy gates.
- `Memory Management` is broadened to **Resource Management** to cover both memory-safety properties and structured resource-access patterns, such as DOM traversal, database record retrieval, or configuration lookup.

## Rationale and Disambiguation Heuristics

When a code region could plausibly map to multiple areas, labeling prioritizes the primary boundary crossed by the code, that is, the first major trust or abstraction boundary at which untrusted data is interpreted or applied. It also favors mechanism over intent, meaning that the subsystem where the risky behavior occurs is labeled rather than the feature’s higher-level purpose.

To reduce ambiguity, two deterministic tie-breakers are applied:

- **Parser override**: if the root-cause region lies in parser, decoder, serializer, or parser-like configuration logic, label it as **String Processing** for textual structured formats such as XML or JSON, and as **File Processing** for file or archive formats and path-containment logic.
- **Exec override**: if the code constructs or executes OS commands or scripts from inputs, label it as **Program Invocation** even if the surrounding feature appears file-oriented or diagnostic.