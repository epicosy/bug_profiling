# CVSSv3 Inconsistency Measure

This document defines the metric used to detect and exclude CVEs with inconsistent CVSSv3 assessments. While CVSSv3 scores are intended to provide a stable characterization of exploitability and impact, some CVEs contain multiple assessments from different sources whose qualitative metrics diverge. To ensure a precision-oriented corpus, we quantify such divergence and exclude CVEs whose assessments are not fully aligned.

CVSSv3 inconsistency is evaluated after status, CPE, and CWE filtering. All computations are performed using structured CVSSv3 objects provided by the `nvdutils` Python package.

## Pairwise Inconsistency Computation

Given two CVSSv3 assessments \(A\) and \(B\) for the same CVE, we compute a pairwise inconsistency score by comparing their base and impact metrics. Each qualitative CVSSv3 metric is mapped to a numerical value reflecting relative severity or likelihood, using the standard metric values defined in the CVSSv3 specification: <https://www.first.org/cvss/v3-0/specification-document#8-4-Metrics-Levels>.

These values are treated as fixed and comparable across assessments. Scope is handled separately. If the Scope values differ between the two assessments, a penalty of \(1\) is added; otherwise, no penalty is applied. For *Privileges Required*, different numeric mappings are used depending on whether Scope is *Changed* or *Unchanged*, in accordance with the CVSSv3 specification.

Let \(M\) denote the set of aligned base and impact metrics excluding Scope, and let \(v_{m}^{A}\) and \(v_{m}^{B}\) be the numeric values of metric \(m \in M\) under assessments \(A\) and \(B\). For each metric, we compute the normalized difference \(d_m\) as

\[
d_m = \frac{|v_{m}^{A} - v_{m}^{B}|}{\max(v_m) - \min(v_m)}
\]

The pairwise inconsistency score \(I(A,B)\) is then defined as

\[
I(A,B) = \frac{\mathbb{1}[\text{Scope}_A \neq \text{Scope}_B] + \sum_{m \in M} d_m}{|M| + 1}
\]

which yields a value in the interval \([0,1]\).

## Aggregation, Threshold Rule, and Exclusion Semantics

If a CVE contains more than two CVSSv3 assessments, all pairwise inconsistency scores are computed and averaged. If all assessments share an identical CVSS vector string, the inconsistency score is defined as \(0\). CVEs with no CVSSv3 assessments are treated as **incomplete**.

We apply a strict threshold: CVEs with a CVSSv3 inconsistency score strictly greater than \(0\) are excluded and classified as **invalid**. This corresponds to requiring exact agreement across all qualitative CVSSv3 base and impact metrics, including Scope, among all available assessments. This zero-tolerance rule reflects a deliberate precision-over-recall design choice.

## Worked Example

Consider a CVE with two CVSSv3 assessments that differ only in Attack Vector: one specifies *NETWORK* (\(0.85\)) and the other *LOCAL* (\(0.55\)), while all other metrics and Scope agree. The normalized difference for Attack Vector is

\[
\frac{0.85 - 0.55}{0.85 - 0.20} \approx 0.46
\]

With no Scope penalty and seven total metrics, the resulting inconsistency score is non-zero, and the CVE is therefore excluded under the threshold rule.

## Rule Summary

A CVE passes this stage only if:

- It has at least one CVSSv3 assessment.
- All available CVSSv3 assessments agree exactly on all qualitative base and impact metrics, including Scope.

Otherwise, it is excluded as **incomplete** or **invalid**, according to the rules above.