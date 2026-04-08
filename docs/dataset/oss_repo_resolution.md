# OSS Repository Resolution and Application-Level Traceability

This document describes how curated CVEs are restricted to open-source, application-level components for which bug–error–failure chains can be reconstructed from public code artifacts. The procedure builds on the CPE normalization and product dictionary construction described in [CPE Dictionary Processing and Consistency Checks](cpe_rules.md), with the additional constraint that only CPE entries whose `part` field is marked as application (`a`) are retained. Records referencing operating systems (`o`) or hardware (`h`) are excluded, as these broaden the failure boundary beyond a single component.

## Repository Linkage Sources and Precedence

For each retained `(vendor, product)` pair, we attempt to resolve a corresponding GitHub repository using two complementary linkage signals.

The primary source is the SCANOSS `purl2cpe` alignment dataset (version `autodump_20251230`), which maps CPE identifiers to ecosystem Package URLs (PURLs): <https://github.com/scanoss/purl2cpe/commit/095fd458b27c7b9df7053db745f8e2ca6c74db4a>. Only PURLs of type `github` are retained, yielding candidate GitHub repositories associated with each product. From 2,356,712 CPE–PURL pairs, this process produces 20,016 unique vendor–product–repository mappings for GitHub-hosted projects.

Direct repository references embedded in CPE metadata are used as a secondary signal. Reference URLs tagged as *Product*, *Project*, or *Version* with `github.com` are parsed to recover canonical `owner/repository` identifiers. These direct mappings are added only when no repository has already been established for the corresponding product via the `purl2cpe` crosswalk, ensuring a single canonical repository per product while avoiding source conflicts.

## Repository Resolvability

All candidate repositories are validated using the `github-lib` Python package, which interfaces with the GitHub API to confirm repository existence, accessibility, and canonical ownership: <https://pypi.org/project/github-lib/>

Validation resolves redirects, normalizes owner and repository identifiers, and excludes repositories that are unavailable, deleted, or inaccessible at query time. Forks are accepted only when they correspond to the canonical upstream project as determined by GitHub metadata.

A product is classified as **resolvable** if a stable GitHub owner and repository identifier can be confirmed through this process. Products whose repositories cannot be located or validated are labeled **unresolvable** and excluded from downstream analysis.

Applying these checks yields 14,876 resolvable open-source application products out of 15,329 GitHub-linked application entries, with 454 repositories excluded due to resolution or availability failures.

## CVE-Level OSS Inclusion

At the CVE level, repository resolution is evaluated across all affected products listed in the vulnerability configuration. A CVE is retained for OSS-based analysis if it affects at least one valid, non-deprecated product that maps to a resolvable open-source repository. CVEs whose affected products are exclusively invalid, unresolved, or non-application components are excluded.

Additional configuration-level properties, including multi-product and multi-part cases, are recorded for later analysis.

## Rule Summary

A CVE passes this stage only if:

- It affects at least one valid, non-deprecated CPE product with `part = a`.
- That product maps to a resolvable GitHub repository.
- The repository can be validated as an accessible canonical project.

CVEs affecting only unresolved, invalid, deprecated, or non-application products are excluded.