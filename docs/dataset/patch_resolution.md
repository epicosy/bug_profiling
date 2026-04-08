# Patch Resolution and Validation

This stage operates on the subset of CVEs that pass description screening and entity extraction (see [Quality Screening of Descriptions and Extraction of Vulnerability Entities](description_quality.md)) and aims to identify a concrete, accessible patch that can serve as evidence for the underlying bug. Only CVEs for which a valid patch can be unambiguously resolved and inspected are retained for downstream bug–error–failure reconstruction.

## Candidate Patch Identification from References

Patch discovery is driven by the `references` field of each CVE record. We inspect all reference URLs and retain only those that resolve to GitHub resources, including direct commit and issue URLs that can be deterministically mapped to a fixing commit. Non-GitHub links, such as advisories, mailing lists, and release notes, are ignored.

For each CVE, candidate references are evaluated against the set of previously resolved OSS products (see [OSS Repository Resolution and Application-Level Traceability](oss_repo_resolution.md)). A reference is considered eligible only if the resolved GitHub repository matches the affected product’s canonical repository, as determined by stable `owner_id` and `repo_id` identifiers. This prevents cross-project contamination when a CVE references multiple repositories or third-party forks.

Issue URLs are followed to retrieve the associated fixing commit when available; direct commit URLs are resolved by commit hash. References that do not yield a commit object are discarded.

## Patch Availability, Exclusion, and Filtering

A CVE is considered to have a **resolvable patch** if at least one reference yields a commit that:

- Exists in the validated repository.
- Is accessible via the GitHub API.
- Can be retrieved without ambiguity.

CVEs are excluded at this stage if all candidate references fail due to one or more of the following conditions:

- Deleted or renamed repositories.
- Private or inaccessible forks.
- Missing commits.
- Repository–product mismatches.
- Unresolved issue-to-commit mappings.

To improve robustness and reduce redundant API calls, resolved repositories, commits, and failed lookups are cached. Repositories previously confirmed as unavailable are not re-queried.

For each resolved commit, we retrieve the full diff and apply additional validation to ensure that the patch provides meaningful bug evidence. Only diffs affecting source files in a predefined set of target programming languages are retained; non-code files and test-only changes are excluded. Commits that modify an excessive number of lines, above a fixed threshold, are discarded to avoid large refactorings or mixed-purpose changes that obscure the bug. If no qualifying diff files remain after this filtering, the CVE is excluded from analysis.

## Patch Summarization and Root-Cause Selection

Validated diffs are summarized at the file level using a dedicated diff-to-text language model: <https://huggingface.co/hks350d/git-diff-to-commit-gemma-3-270m>

Each file-level summary is parsed into a structured form consisting of a high-level fix type, such as *bugfix* or *security*, and a natural-language description of the changes. When multiple candidate files are present, the most probable root-cause location is selected by combining:

- Semantic similarity between the original commit message and the generated summaries.
- A fixed prior over fix types that favors security-relevant and corrective changes.

If no valid summary can be produced, the commit message itself is retained as a fallback root-cause description.

CVEs for which no patch passes all resolution, validation, and summarization steps are classified as having no resolvable patch and are excluded from the corpus. In practice, these summaries are not always semantically faithful to the underlying change and are therefore used as auxiliary signals rather than as direct representations of the bug.

## Rule Summary

A CVE passes this stage only if:

- At least one GitHub reference resolves to a fixing commit in the canonical repository of an affected product.
- The commit is accessible and unambiguous.
- The diff contains qualifying source-code changes after file-type and size filtering.
- At least one candidate patch survives resolution, validation, and summarization.

CVEs with no qualifying patch are excluded from downstream reconstruction.