# Profiling Security Bugs in Open-Source Software

> **Note:** The dataset containing the vulnerability analysis, labels, and notes is not yet publicly available. It will be made available upon acceptance of the paper.

This repository contains the artifacts for the paper *"Profiling Security Bugs in Open-Source Software"*, submitted to EMSE. 
The paper investigates whether security vulnerabilities can be characterized through **bug profiles** — recurring bug patterns across software contexts — and **manifestation chains** — links between bugs, propagated errors, and observed failures. It analyzes patches for 58 critical vulnerabilities in open-source applications, manually labeling each case across five axes: *cause*, *operation*, *functional area*, *software type*, and *programming language*.

---

## Repository Structure

```
bug_profiling/
├── config/ # Configuration files for scripts
│ ├── language_extension_mapping.json # Maps file extensions to programming languages
│ └── sankey.json # Layout configuration for Sankey diagrams
├── data/ # Input data used for case selection and filtering
│ ├── annotation_history.xlsx # Logs and tracking records of annotation sessions
│ ├── annotator_irr_labels.csv # Annotator's labels for IRR study
│ ├── cve_ids.csv # CVE identifiers collected from NVD
│ ├── cwe_ids.csv # CWE identifiers used for filtering
│ ├── invalid_products.csv # Products excluded during scoping
│ ├── key_details.csv # Key vulnerability details extracted from CVE descriptions (weakness, impact, attacker, etc.)
│ ├── oss_products.csv # Open-source products resolved from CPE entries
│ ├── reconciliation.xlsx # Discrepancy reconciliation between annotator and reviewer labels
│ └── reviewer_irr_labels.csv # Reviewer's labels for IRR study
├── docs/ # Documentation for dataset construction and labeling
│ ├── dataset/ # Rules and criteria used to build the candidate dataset
│ │ ├── README.md # Overview of the dataset construction process
│ │ ├── cpe_rules.md # Rules for resolving CPE entries to OSS repositories
│ │ ├── cvss_filters.md # CVSS-based filtering criteria for case selection
│ │ ├── cvss_inconsistency_score.md # Scoring method for detecting CVSS inconsistencies
│ │ ├── cwe_rules.md # CWE-based filtering and exclusion rules
│ │ ├── description_quality.md # Criteria for assessing CVE description quality and CVE detail extraction process
│ │ ├── oss_repo_resolution.md # Process for resolving OSS repositories from CPEs
│ │ ├── patch_resolution.md # Rules for identifying and validating patches
│ │ └── status_tag_rules.md # Tag rules for tracking case status
│ └── labeling/ # Taxonomies and mappings used for manual labeling
│ ├── README.md # Overview of the labeling process and axes
│ ├── error_cwe_mapping.md # Mapping from CWE entries to error types 
│ ├── failure_impact_mapping.md # Mapping from impact values to failure types 
│ ├── functional_area_taxonomy.md # Taxonomy for the functional area label axis
│ ├── root_cause_taxonomy.md # Taxonomy for the cause and operation label axes
│ └── software_type_taxonomy.md # Taxonomy for the software type label axis
├── figures/ # Figures generated for the paper
│ ├── cwe_categories_comparison.png
│ ├── heatmap_*_functional_area_operation_label.png
│ ├── heatmap_*_language_operation_label.png
│ ├── heatmap_*_software_type_operation_label.png
│ ├── hierarchical_regex_extraction.png
│ └── sankey_*.png
├── results/ # Aggregated counts derived from the data
│ ├── cve_counts.json # CVE counts at various filtering stages
│ ├── extraction_counts.json # Counts from the CVE detail extraction step
│ └── products_counts.json # Counts of resolved OSS products
├── scripts/ # Python scripts for data collection, visualization, and utilities
│ ├── get_cve_ids.py # Collects CVE IDs from NVD matching the scoping criteria
│ ├── get_cwe_ids.py # Retrieves CWE IDs relevant to the study
│ ├── get_oss_products.py # Resolves OSS products from CPE data
│ ├── extract_key_details.py # Extracts vulnerability and patch details per CVE
│ ├── requirements.txt # Python dependencies for the scripts
│ ├── plots/ # Scripts for generating the paper's figures
│ │   ├── heatmap_context.py # Heatmaps of root cause labels across context axes
│ │   ├── sankey_chain.py # Sankey diagram for cause–error–failure chains
│ │   ├── sankey_confined_cves.py # Sankey for CVEs after confinement filtering
│ │   ├── sankey_critical_oss_cves.py # Sankey for critical OSS CVEs
│ │   ├── sankey_curated_cves.py # Sankey for the metadata curated CVEs
│ │   └── sankey_extraction.py # Sankey for the key detail extraction stage
│ └── utils/ # Utility scripts for stats, IRR scores, and other helpers
│     ├── history.py # Tracks dataset revisions and history
│     ├── irr_score.py # Computes IRR scores using Cohen's kappa
│     ├── pick_cases.py # Randomly selects 15 cases from the dataset for the IRR study
│     └── stats.py # Computes dataset and prompt statistics
└── 
```


---

## Data Directory

The `data/` directory contains the datasets and metadata files used across the data collection, scoping, extraction, and validation pipeline:

- **`annotation_history.xlsx`** — Tracking logs and session records for manual annotation, capturing annotation dates, time durations, and tool interaction sessions.
- **`annotator_irr_labels.csv`** — Root cause labels (*cause*, *operation*), patch URLs, and bug notes assigned by the primary annotator for the 15 cases selected for the Inter-Rater Reliability (IRR) study.
- **`cve_ids.csv`** — Scoped CVE identifiers retrieved from NVD along with confinement flags (`in_oss_prod`, `is_multi_prod`, `affects_app`, `is_multi_part`).
- **`cwe_ids.csv`** — Active CWE identifiers along with their names, abstraction levels, and categories used for filtering and categorization.
- **`invalid_products.csv`** — CPE product entries excluded during scoping, annotated with exclusion reasons (e.g., deprecated, non-OSS, hardware, OS).
- **`key_details.csv`** — Vulnerability and patch details extracted from CVE descriptions (including weakness, attacker, impact, component, file name, and patch commit SHA).
- **`oss_products.csv`** — Open-source products resolved from CPE entries, mapping vendor and product identifiers to their corresponding GitHub repository owners and names.
- **`reconciliation.xlsx`** — Label reconciliation sheet for the IRR study, documenting initial discrepancies between the annotator and reviewer, discussion notes, and final reconciled labels.
- **`reviewer_irr_labels.csv`** — Root cause labels (*cause*, *operation*), comments, and notes independently assigned by the secondary reviewer for the IRR study cases.

---

## Getting Started

### Requirements

#### Environment & Dependencies

- **Python Runtime**: Python 3.10.7
- **Dependencies**: Install the Python packages via:

```bash
pip install -r scripts/requirements.txt
```

#### External Data Prerequisites

Running the data collection scripts requires the following external datasets:
- **NVD JSON Data Feeds**: NVD JSON data feeds dated 31-12-2025 ([commit `8d0e8eb`](https://github.com/fkie-cad/nvd-json-data-feeds/commit/8d0e8eba64c0d6bf09c49fbf45fbcd5c17cc8a60)).
- **NVD CPE Dictionary**: NVD CPE Dictionary in JSON format (CPE specification version 2.3), corresponding to the snapshot dated 29-12-2025.

#### Credentials & Configuration

Some scripts require additional credentials and configuration:
- **`GITHUB_TOKEN`**: A GitHub personal access token must be set as an environment variable for running `scripts/get_oss_products.py` and `scripts/extract_key_details.py`.
- **Hugging Face**: `scripts/extract_key_details.py` requires Hugging Face authentication configured (e.g., via `huggingface-cli login` or by setting the `HF_TOKEN` environment variable).

### Data Collection

The scripts under `scripts/` reproduce the data collection pipeline in the following order:

1. **`scripts/get_oss_products.py`** — Resolves CPE entries to open-source product repositories (requires a GitHub token). Output: `data/oss_products.csv`.
2. **`scripts/get_cwe_ids.py`** — Retrieves active CWE IDs. Output: `data/cwe_ids.csv`.
3. **`scripts/get_cve_ids.py`** — Queries NVD for CVE IDs matching the scoping criteria (critical severity, OSS products, etc.). Output: `data/cve_ids.csv`.
4. **`scripts/extract_key_details.py`** — Extracts vulnerability details and patch commits per CVE (requires a GitHub token and Hugging Face configured). Output: `data/key_details.csv`.

### Utilities

The `scripts/utils/` directory contains utility scripts for computing dataset statistics, calculating inter-rater reliability (IRR) scores, randomly selecting cases for review, and tracking dataset revisions, among others.

### Figures

Each script in `scripts/plots/` generates one or more of the figures in `figures/`. They take the files in `data/` as input and use the layout settings in `config/sankey.json`.

---

## Documentation
> **Note:** Please refer to the appendix in the paper for the most recent version of the labeling documentation.

The `docs/` directory documents the implementation details on dataset construction and the background on the classification used for labeling:

- **`docs/dataset/`** — Covers the scoping rules applied to CVE, CWE, CPE, and CVSS data, as well as the criteria for patch resolution and description quality assessment. Reviewers seeking to understand how the 55 cases were selected should start with `docs/dataset/README.md`.
- **`docs/labeling/`** — Contains the taxonomies used for each label axis (*cause*, *operation*, *functional area*, *software type*) and the mappings used to derive error and failure labels. Reviewers seeking to understand the labeling methodology should start with `docs/labeling/README.md`.
