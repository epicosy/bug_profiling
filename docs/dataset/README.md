# Dataset Construction: Filtering and Curation

This section summarizes the sequential filtering and curation pipeline used to derive a high-integrity vulnerability dataset from raw NVD records for bug–error–failure analysis.

The process begins by normalizing entry status and tag metadata to remove invalid or ambiguous records ([Status and tag filters](status_tag_rules.md)), followed by CPE dictionary processing to enforce consistent, application-level product identification ([CPE processing](cpe_rules.md)) and the application of CWE eligibility constraints to retain only well-defined and allowed weakness classes ([CWE eligibility](cwe_rules.md)). CVSSv3 metrics are then examined for completeness and internal consistency, and additional scoring constraints are imposed to ensure stable and comparable impact characteristics ([CVSSv3 inconsistency score](cvss_inconsistency_score.md); [CVSS filters](cvss_filters.md)). Surviving CVEs are mapped to canonical open-source repositories through CPE- and reference-based validation ([OSS repository resolution](oss_repo_resolution.md)), after which vulnerability descriptions are screened for extractable manifestation entities and corresponding patches are resolved and validated. Only entries that yield a concrete, well-scoped code change suitable for root-cause reconstruction are retained in the final dataset ([Description quality and extraction](description_quality.md); [Patch resolution and validation](patch_resolution.md)).

## Contents

- [Status and tag filters](status_tag_rules.md)
- [CPE processing](cpe_rules.md)
- [CWE eligibility](cwe_rules.md)
- [CVSSv3 inconsistency score](cvss_inconsistency_score.md)
- [CVSS filters](cvss_filters.md)
- [OSS repository resolution](oss_repo_resolution.md)
- [Description quality and extraction](description_quality.md)
- [Patch resolution and validation](patch_resolution.md)
