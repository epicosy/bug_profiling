# NVD Status and Tag Filters

This document specifies the filtering rules applied to CVE records based on NVD analysis status and assigned tags. Although both invalid and incomplete records are excluded from the curated corpus, we distinguish between these categories explicitly because they are reported separately in the filtering breakdown shown in the paper.

## Accepted and Excluded NVD Statuses

Each CVE in the NVD feed is associated with a status indicating the state of NVD analysis. We retain only CVEs whose status reflects a completed analysis: *Analyzed* or *Modified*.

Excluded statuses are divided into two categories:

- *REJECTED* is treated as **invalid**, as the corresponding identifier has been withdrawn or determined to be erroneous.
- *RECEIVED*, *AWAITING_ANALYSIS*, *UNDERGOING_ANALYSIS*, and *DEFERRED* are treated as **incomplete**, since their metadata may be partial, unstable, or subject to future revision.

Both categories are excluded from downstream analysis, but the distinction is preserved for reporting and visualization.

## Excluded Tags

Independently of status, CVEs are also filtered by NVD tags that indicate semantic ambiguity or limited interpretability.

- *disputed* is treated as **invalid**, reflecting unresolved disagreement regarding the vulnerability’s validity or scope.
- *unsupported-when-assigned* is treated as **invalid**, indicating that the affected product was already end-of-life at the time of CVE assignment.

The presence of any excluded tag is sufficient to disqualify a CVE.

## Rule Summary

A CVE passes this stage only if:

- Its NVD status is *Analyzed* or *Modified*.
- It does not carry any excluded tag.

Otherwise, it is excluded as either **invalid** or **incomplete**, according to the rules above.