# CPE Dictionary Processing and Consistency Checks

This document describes how CPE metadata is parsed, normalized, and validated to ensure that CVE platform annotations can be mapped to coherent software products. CPE loading, grouping, and validation are applied during ingestion, before any CVE–CPE association checks.

## CPE Dictionary Snapshot and Parsing

We use the official NVD CPE Dictionary in JSON format (CPE specification version 2.3), corresponding to the snapshot dated **29-12-2025**. JSON feeds are used exclusively, as the XML representation has been deprecated by NVD.

All entries are parsed using `cpelib`, a custom Python library developed for this work. It provides structured access to CPE fields and preserves dictionary metadata such as deprecation flags and references.

## Vendor–Product Grouping and Consistency Checks

All parsed CPE entries are grouped by their *(vendor, product)* tuple, collapsing version- and configuration-specific CPEs into a single product-level entity. From 1,491,866 CPE entries, this yields 143,002 unique vendor–product pairs.

Validation is performed at this grouped level. A vendor–product pair is excluded if it satisfies either of the following conditions:

- **Deprecated product.** A vendor–product pair is labeled *deprecated* if all associated CPE entries are marked as deprecated in the dictionary. Such products are excluded because they no longer represent actively referenceable software artifacts.
- **Inconsistent product.** A vendor–product pair is labeled *inconsistent* if its associated CPE entries span multiple incompatible CPE part types. In particular, mixtures of *application*, *operating system*, and *hardware* within a single vendor–product group are treated as semantic inconsistencies and excluded to prevent ambiguous software-type attribution.

## Filtering and Labeling Outcome

Across the dictionary snapshot used in this study, 3,644 vendor–product pairs are classified as deprecated or inconsistent and removed from the eligible CPE set.

Each remaining vendor–product pair is assigned a single normalized product label — *application*, *operating system*, or *hardware* — derived from its CPE part type. This guarantees a unique and internally consistent product classification for all CPEs propagated to downstream analyses.

## Rule Summary

A vendor–product pair passes this stage only if:

- At least one associated CPE entry is not deprecated.
- All associated CPE entries agree on a single CPE part type.

Each retained pair is then assigned one normalized product label for downstream use.