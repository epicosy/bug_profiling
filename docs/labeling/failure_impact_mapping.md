# Failure Taxonomy and Impact Mapping

This document defines the failure taxonomy used to label the failure side of reconstructed vulnerability chains and specifies how impact statements from CVE descriptions are mapped into normalized categories. Because CVE impact phrasing varies in form and granularity, these statements are mapped into a small set of failure labels capturing the externally observable consequences of exploitation. The mapping follows recurring patterns shared across established frameworks, leveraging their conceptual overlap to ensure consistent and comparable labeling across cases.

## Conceptual Basis

The taxonomy is grounded in classical [dependability theory](https://ieeexplore.ieee.org/document/1335465), in which a *failure* is defined as a deviation of delivered service from its specified or intended behavior. In the fault–error–failure chain, failures represent the externally visible outcomes that arise when internal errors propagate beyond the system boundary.

Unlike bugs and errors, failures in security contexts are rarely standardized at a fine granularity. 
[Dependability theory](https://ieeexplore.ieee.org/document/1335465) classifies failures into abstract categories such as content, timing, and halt failures, which are suitable for general system analysis but too coarse for vulnerability characterization. In practice, security failures are usually described through their *technical impact*, that is, what an attacker gains or what service property is violated as a result of exploitation.

Multiple standards and frameworks converge on this notion of impact:

- CVE descriptions explicitly include [impact-oriented phrasing](https://www.cve.org/Resources/General/Key-Details-Phrasing.pdf) indicating what an attacker gains.
- CWE captures [technical impacts](https://cwe.mitre.org/cwraf/ti_scorecard.html) in the `Common_Consequences` element.
- [CAPEC](https://capec.mitre.org/) enumerates common attack consequences such as privilege escalation and code execution.
- [CVSS](https://dl.acm.org/doi/10.1109/MSP.2006.145) models impact in terms of confidentiality, integrity, and availability.
- [STRIDE](https://learn.microsoft.com/en-us/azure/security/develop/threat-modeling-tool-threats) similarly describes externally visible security failures.
- [NIST’s Vulnerability Data Ontology](https://pages.nist.gov/vulntology/specification/) and [Bugs Framework](https://pages.nist.gov/BF/) also define failures as recognized results of exploitation, such as code execution or information exposure.

Although these frameworks use different terminology, they exhibit substantial conceptual overlap.

## Failure Categories

Based on this convergence and on empirical analysis of CVE impact descriptions, we adopt a small set of failure categories that reflect the most common externally observable consequences of exploitation. We use the CVE impact field as a starting point, as it maps most directly to observed practice, with minor terminological normalization and extensions.

The resulting failure categories are:

- **Code Execution**: the attacker can execute arbitrary or unauthorized code or commands within the vulnerable system.
- **Information Exposure**: the attacker can read, infer, or otherwise obtain sensitive or protected information.
- **Denial of Service**: the attacker can disrupt normal service operation, causing crashes, hangs, or resource exhaustion.
- **Elevation of Privilege**: the attacker can gain privileges or capabilities beyond those initially authorized.
- **Tampering**: the attacker can modify data, state, or system artifacts in an unauthorized manner.
- **Bypass**: the attacker can circumvent a protection or enforcement mechanism, such as authentication or authorization checks.

These categories describe failures strictly at the service boundary. They characterize what observable capability, access, or disruption results from exploitation, independently of the internal error that enabled it.

## Impact-to-Failure Mapping

Failures are identified by extracting impact-related phrases from CVE descriptions and labeling them using the failure categories defined above. The mapping is phrase-driven and reflects how impacts are described in practice, focusing on what capability the attacker gains or what service property is violated.

Representative mappings include:

- Phrases indicating execution of attacker-controlled code or commands, such as *execute arbitrary code* or *remote code execution*, are labeled **Code Execution**.
- Phrases describing service disruption or crashes, such as *denial of service* or *cause a crash*, are labeled **Denial of Service**.
- Phrases referring to unauthorized disclosure of sensitive data, such as *information disclosure* or *read internal files*, are labeled **Information Exposure**.
- Statements indicating unauthorized privilege gain, such as *escalate privileges*, are labeled **Elevation of Privilege**.
- Descriptions of unauthorized modification of data or system artifacts, such as *write arbitrary files* or *memory corruption*, are labeled **Tampering**.
- Phrases describing circumvention of protection mechanisms, such as *bypass authentication*, are labeled **Bypass**.

## Multi-Consequence Handling

A single vulnerability may enable multiple failures, for example information exposure followed by code execution. When multiple consequences are described, a single failure label is assigned using the following rule:

- Select the **most severe** failure when severity can be ordered unambiguously.
- Otherwise, select the **first enabled consequence** in the exploitation chain.

This rule avoids overcounting while preserving the dominant externally observable impact.

## Protocol

Failure labeling follows a fixed protocol:

1. Extract impact-related phrases from the CVE description.
2. Map each extracted concept to a failure category.
3. Apply the multi-consequence handling rule to select a single failure label.

This process ensures that failure labels reflect observable consequences, consistent with dependability theory and with the manifestation-side objectives of this study.