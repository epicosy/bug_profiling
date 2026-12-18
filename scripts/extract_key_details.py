import json
import pandas as pd

from tqdm import tqdm
from os import environ
from pathlib import Path
from pydantic import BaseModel
from typing import Dict, Optional, List, Set, Tuple

from gitlib import GitClient

from cpelib.types.product import Product
from cve_driller.driller import CVEDriller
from nvdutils.models.references import References
from nvdutils.loaders.json.default import JSONDefaultLoader

from gitlib.models.url import GithubCommitUrl, GithubIssueUrl
from gitlib.parsers.url.base import GithubUrlParser
from gitlib.common.exceptions import GitLibException

from nltk.tokenize import sent_tokenize
from sentence_transformers import SentenceTransformer
from transformers import AutoTokenizer, AutoModelForCausalLM, AutoModelForSequenceClassification, pipeline


root_path = Path(__file__).parent.parent
data_path = root_path / "data"
config_path = root_path / "config"
results_path = root_path / "results"

nvd_data_path = Path("~/.nvdutils/nvd-json-data-feeds")

dataset_path = data_path / "cve_ids.csv"
extraction_counts_path = results_path / "extraction_counts.json"
acceptability_score_path = results_path / "acceptability_scores.json"
language_extension_mapping_path = config_path / "language_extension_mapping.json"


ACCEPTABILITY_SCORE_THRESHOLD = 0.5
TARGET_EXTENSIONS = [_v for lst in json.load(open(language_extension_mapping_path, "r"))["primary"].values() for _v in lst]
TARGET_EXTENSIONS.extend([".pyx", ".pxd", ".cu", ".sh"])

GITHUB_TOKEN = environ.get("GITHUB_TOKEN")

if not GITHUB_TOKEN:
    raise ValueError("GITHUB_TOKEN environment variable not set")


class ExtractionCounts(BaseModel):
    total: int
    multi_sentence: int = 0
    grammatically_unacceptable: int = 0
    matched: int = 0
    has_entities: int = 0
    no_patch: int = 0
    no_diff_files: int = 0


class GithubWrapper:
    def __init__(self, cache_df_path: Path = data_path / "oss_products.csv"):
        self.client = GitClient(GITHUB_TOKEN)
        self.rate_limit_reached = False
        self.cache = {}
        self.repos = {}
        self.commits = {}
        self.not_found = []

        if cache_df_path.exists():
            self.cache_df = pd.read_csv(cache_df_path)
            print(f"Loaded {len(self.cache_df)} rows from cache.")
            self.not_found = self.cache_df[self.cache_df["not_found"]].apply(lambda x: f"{x['owner']}/{x['repo']}", axis=1).to_list()
            print(f"Found {len(self.not_found)} repos not found in GitHub.")
            self.cache_df = self.cache_df[~self.cache_df["not_found"]]

            for (owner, owner_id), rows in self.cache_df.groupby(["owner", "owner_id"]):
                self.cache[owner] = {"id": owner_id, "repos": {}}
                for _, row in rows.iterrows():
                    self.cache[owner]["repos"][row["repo"]] = row["repo_id"]
        else:
            raise ValueError(f"Cache file {cache_df_path} not found.")

    def get_owner_id(self, owner: str) -> Optional[int]:
        if owner in self.cache:
            return self.cache[owner]["id"]
        elif owner in self.not_found:
            return None
        try:
            try:
                org = self.client.git_api.get_organization(owner)

                if org:
                    self.cache[owner] = {"id": org.id, "repos": {}}
                    print(f"Owner {owner} is an organization. Using organization ID: {org.id}")
                    return org.id
            except Exception as e:
                if 'limit exhausted' in str(e):
                    print("GitHub API rate limit exhausted. Stopping queries.")
                    raise

            user = self.client.git_api.get_user(owner)

            if user:
                self.cache[owner] = {"id": user.id, "repos": {}}
                print(f"Owner {owner} is a user. Using user ID: {user.id}")
                return user.id

        except GitLibException as gle:
            if 'limit exhausted' in str(gle):
                print("GitHub API rate limit exhausted. Stopping queries.")
                raise
            else:
                print(f"Error querying GitHub owner: {owner}, Error: {gle}")

        except Exception as e:
            print(f"Unexpected error querying owner {owner}: {e}")

        self.not_found.append(owner)

        return None

    def __call__(self, owner: str, name: str) -> tuple:
        repo_path = f"{owner}/{name}"

        if repo_path in self.not_found:
            return None, None

        if owner in self.cache:
            if name in self.cache[owner]["repos"]:
                return self.cache[owner]["id"], self.cache[owner]["repos"][name]

        owner_id = self.get_owner_id(owner)

        if owner_id is None:
            return None, None

        try:
            repo = self.client.get_repo(owner=owner, project=name, raise_err=True)
            self.repos[repo_path] = repo
            self.cache[owner]["repos"][name] = repo.repo.id

            return self.cache[owner]["id"], self.cache[owner]["repos"][name]
        except GitLibException as gle:
            if 'limit exhausted' in str(gle):
                print("GitHub API rate limit exhausted. Stopping queries.")
                raise
            else:
                print(f"Error querying GitHub repository: {owner}/{name}, Error: {gle}")
                self.not_found.append(repo_path)
                return None, None
        except Exception as e:
            print(f"Unexpected error querying repository {owner}/{name}: {e}")
            self.not_found.append(repo_path)
            return None, None

    def get_commit_info(
            self, owner: str, repo_name: str, patch_sha: str, max_changes: int = None
    ) -> Optional[Tuple[str, Dict[str, str]]]:
        # TODO: should add some heuristics to skip added/deleted/long/etc. files
        repo_path = f"{owner}/{repo_name}"
        commit_id = f"{repo_path}/{patch_sha}"

        if repo_path in self.repos:
            repo = self.repos[repo_path]
        else:
            repo = self.client.get_repo(owner=owner, project=repo_name)

        if commit_id in self.commits:
            commit = self.commits[commit_id]
        else:
            commit = repo.get_commit(sha=patch_sha)

        if not commit:
            print(f"No commits found for {patch_sha} in {repo.name}")
            return None

        diff_files = {}
        target_sha = commit.sha

        for diff_part in commit.diff.split("diff --git "):
            if not diff_part.strip():
                continue

            diff_part_lines = diff_part.split("\n")

            files = diff_part_lines[0].split(" ")

            if not len(files) == 2:
                print(f"Skipping invalid diff part {diff_part_lines[0]} for {target_sha} in {repo.name}")
                continue

            a_file, b_file = files
            file_name = a_file.split("a/")[-1]

            if Path(file_name).suffix not in TARGET_EXTENSIONS:
                # TODO: should check the target secondary extensions if all patch files are not in target extensions
                print(f"Skipping non-target file {file_name} for {target_sha} in {repo.name}")
                continue
            # TODO: replace camelCase with snake_case
            file_terms = set(diff_part_lines[0].strip().replace("_", " ").replace("/", " ").replace(".", " ").split())

            if len(file_terms.intersection(["test", "tests"])) > 0:
                print(f"Skipping test file {diff_part_lines[0]} for {target_sha} in {repo.name}")
                continue

            # TODO: temporary solution, should be replaced with stats provided by GitHub
            changes = len([line for line in diff_part_lines if len(line) > 2 and line[0:2] in ["- ", "+ "]])

            if max_changes and changes > max_changes:
                print(f"Skipping file {file_name} with {changes} changes for {target_sha} in {repo.name}")
                continue

            diff_files[file_name] = "diff --git " + diff_part

        return commit.message, diff_files

    def get_commits_from_references(self, references: List[str], target_repo_id: int = None) -> Optional[Dict[str, str]]:
        visited = set()
        # TODO: add logic to return the earliest patch

        for reference in references:
            str_url = reference

            if str_url in visited:
                continue

            visited.add(str_url)
            url_parser = GithubUrlParser(reference)
            git_url = url_parser()

            if not git_url:
                continue

            find_commit = False

            if isinstance(git_url, GithubIssueUrl):
                find_commit = True
            elif not isinstance(git_url, GithubCommitUrl):
                continue

            repo_path = str(git_url)

            if repo_path in self.not_found:
                continue

            owner_id, repo_id = self(owner=git_url.owner, name=git_url.repo)

            if not repo_id:
                continue

            if repo_path in self.repos:
                repo = self.repos[repo_path]
            else:
                repo = self.client.get_repo(owner=git_url.owner, project=git_url.repo)

            if target_repo_id and repo_id != target_repo_id:
                print(f"Repository ID mismatch for {git_url}")
                continue

            if find_commit:
                # TODO: improve this logic to avoid unnecessary API calls
                commit = repo.get_commit_from_issue(issue_number=int(git_url.number))

                if not commit:
                    continue

                print(f"Found commit {commit.sha} for {git_url}")

                commit_id = f"{repo_path}/{commit.sha}"
                self.commits[commit_id] = commit
            else:
                commit_id = f"{repo_path}/{git_url.sha}"

                if commit_id in self.not_found:
                    continue

                if commit_id in self.commits:
                    commit = self.commits[commit_id]
                else:
                    commit = repo.get_commit(sha=git_url.sha)

                    if not commit:
                        self.not_found.append(commit_id)
                        continue

                    self.commits[commit_id] = commit

            return {
                "owner_id": owner_id,
                "repo_id": repo_id,
                "patch_sha": commit.sha
            }

        return None

    def find_patch_from_references_for_product(
            self, references: References, target_products: Set[Product]
    ) -> Optional[Dict[str, str]]:
        for vulnerable_product in target_products:
            product_id = f"{vulnerable_product.vendor}:{vulnerable_product.name}"
            results = self.cache_df[self.cache_df["id"] == product_id]

            if len(results) == 0:
                continue

            row = results.iloc[0]
            oss_prod_dict = row.to_dict()

            row_dict = self.get_commits_from_references(
                references=[str(ref.url) for ref in references],
                target_repo_id=oss_prod_dict["repo_id"]
            )

            if row_dict:
                # TODO: should collect all patches
                oss_prod_dict.update(row_dict)

                return oss_prod_dict

        return None


class CommitSummarizer:
    def __init__(self, model_path: str = "hks350d/git-diff-to-commit-gemma-3-270m"):
        github_token = environ.get("GITHUB_TOKEN")

        if not github_token:
            raise ValueError("GITHUB_TOKEN environment variable not set")

        self.git_client = GitClient(github_token)
        self.repo_cache = {}

        print(f"Loading {model_path} model...")
        # Load model and tokenizer (requires you to be logged in, if gated)
        self.tokenizer = AutoTokenizer.from_pretrained(model_path)
        self.tokenizer.pad_token = self.tokenizer.eos_token  # avoids warnings
        self.model = AutoModelForCausalLM.from_pretrained(model_path, device_map="auto")

    def __call__(self, diff_files: Dict[str, str]) -> Dict[str, str]:
        messages = {}

        for file_name, diff_part in diff_files.items():
            message = self.generate_commit_message(diff_part)

            if not message:
                continue

            print(f"Generated message for {file_name}: {message}")
            messages[file_name] = message

        return messages

    def format_prompt(self, diff_text):
        """Format the diff into the exact training data format."""
        user_message = f"\n\n```diff\n{diff_text}\n```"

        # Format using Gemma chat template
        messages = [
            {"role": "user", "content": user_message}
        ]

        prompt = self.tokenizer.apply_chat_template(
            messages, tokenize=False, add_generation_prompt=False
        )

        return prompt

    def generate_commit_message(self, diff_text) -> Optional[str]:
        """Generate a commit message from a git diff."""
        prompt = self.format_prompt(diff_text)

        inputs = self.tokenizer(
            prompt,
            return_tensors="pt",
            truncation=True,
            max_length=2048,
            padding=True
        ).to(self.model.device)

        outputs = self.model.generate(
            **inputs,
            max_new_tokens=100,
            do_sample=False,
        )

        generated_text = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
        # print(generated_text)
        response = generated_text.split("```\nmodel\n")[-1]

        if response.startswith("user\n```diff"):
            return None

        # TODO: improve checks to filter out those no message generation
        return response.strip()


# https://paperswithcode.com/sota/linguistic-acceptability-on-cola
# https://www.promptlayer.com/models/roberta-base-cola
class LinguisticAcceptabilityClassifier:
    def __init__(self, model_path: str = "textattack/roberta-base-CoLA"):
        tok = AutoTokenizer.from_pretrained(model_path)
        mdl = AutoModelForSequenceClassification.from_pretrained(model_path)
        # CoLA acceptability classifier
        self.model = pipeline("text-classification", model=mdl, tokenizer=tok, top_k=None)


    def acceptable_score(self, text: str) -> float:
        # Expect two entries: [{'label': 'LABEL_0','score': p0}, {'label': 'LABEL_1','score': p1}]
        scores = self.model(text)[0]

        for d in scores:
            # treat LABEL_1 as 'acceptable'
            if d["label"] == "LABEL_1":
                return d["score"]

        return 0.0

    def __call__(self, sentence: str, threshold: float = 0.6) -> bool:
        return self.acceptable_score(sentence) >= threshold


def is_multi_sentence(text: str) -> bool:
    sentences = sent_tokenize(text)

    return len(sentences) > 1


class SentenceSimilarityScorer:
    def __init__(self, model_path: str = "basel/ATTACK-BERT"):
        print(f"Loading {model_path} model...")

        self.model = SentenceTransformer(model_path)

    def __call__(self, source: str, targets: List[str]) -> List[float]:
        sentences = [source] + targets
        embeddings = self.model.encode(sentences=sentences)
        similarities = self.model.similarity(embeddings, embeddings)

        return similarities[0, 1:].tolist()


def parse_patch_summary(text: str) -> Optional[Tuple[str, str]]:
    parts = text.split(":", 1)

    if len(parts) != 2:
        print("[DEBUG] Skipping — malformed summary (no ':')")
        return None

    return parts[0].strip(), parts[1].strip()


def select_most_probable_summary(
        patch_message: str, patch_summary: Dict[str, str], sentence_scorer: SentenceSimilarityScorer
) -> Optional[Dict[str, str]]:
    # Fast path
    if len(patch_summary) == 1:
        file_name, summary = patch_summary.popitem()
        parts = parse_patch_summary(summary)

        if not parts:
            return None

        sum_type, sum_text = parts
        return {
            "file_name": file_name,
            "part_type": sum_type,
            "root_cause": sum_text,
            "score": -1,
        }

    summaries = list(patch_summary.values())
    similarities = sentence_scorer(patch_message, summaries)

    type_scores = {
        "security": 1.0,
        "bugfix": 0.85,
        "fix": 0.75,
        "feat": 0.5,
        "refactor": 0.4,
    }

    best_result = None

    for idx, (file, summary) in enumerate(patch_summary.items()):
        print(f"\n[DEBUG] Processing file: {file}")
        print(f"[DEBUG] Raw summary: {summary}")

        parts = parse_patch_summary(summary)
        if not parts:
            continue

        sum_type, sum_text = parts

        if sum_type not in type_scores:
            print(f"[DEBUG] Skipping — unknown type '{sum_type}'")
            continue

        type_score = type_scores[sum_type]
        similarity = similarities[idx]

        score = type_score + similarity

        print(f"[DEBUG] Type: {sum_type} | Type Score: {type_score}")
        print(f"[DEBUG] Similarity: {similarity}")
        print(f"[DEBUG] Score: {score}")

        current = {
            "file_name": file,
            "part_type": sum_type,
            "root_cause": sum_text,
            "score": score,
        }

        if best_result is None or current["score"] > best_result["score"]:
            best_result = current
            #print("[DEBUG] → New best candidate.")

    print("\n[DEBUG] Final selected result:")
    print(best_result)

    return best_result


def main():
    acceptability_scores = {}
    df = pd.read_csv(dataset_path)
    extraction_counts = ExtractionCounts(total=len(df))

    print(f"Number of rows: {len(df)}")

    driller = CVEDriller()
    cve_loader = JSONDefaultLoader(verbose=True)
    linguistic_acceptability_classifier = LinguisticAcceptabilityClassifier()
    commit_summarizer = CommitSummarizer()
    github_wrapper = GithubWrapper()
    sentence_scorer = SentenceSimilarityScorer()

    new_rows = []
    no_diff_files = []

    for i, row in tqdm(df.iterrows(), total=len(df), desc="Extracting key details"):
        cve = cve_loader.load_by_id(cve_id=row["cve_id"], path=nvd_data_path)

        if cve.descriptions.has_multiple_vulnerabilities():
            # TODO: should indicate that such CVEs are skipped
            extraction_counts.multi_sentence += 1
            continue

        description = cve.descriptions.get_eng_description().value

        clean_text = description.replace("'", "").replace('"', "").replace("`", "").strip()
        clean_text = clean_text.split("NOTE: ")[0].strip()

        if is_multi_sentence(clean_text):
            extraction_counts.multi_sentence += 1
            continue

        acceptability_score = linguistic_acceptability_classifier.acceptable_score(clean_text)
        acceptability_scores[cve.id] = acceptability_score

        if acceptability_score < ACCEPTABILITY_SCORE_THRESHOLD:
            extraction_counts.grammatically_unacceptable += 1
            # print(f"{cve.id} labeled as unacceptable: {description}")
            continue

        detail_type, details = driller(clean_text)

        if details:
            extraction_counts.matched += 1

            if len(set(details.keys()).intersection(["weakness", "impact"])) == 2:
                extraction_counts.has_entities += 1

                results = github_wrapper.find_patch_from_references_for_product(
                    cve.references, cve.configurations.vulnerable_products
                )

                if not results:
                    extraction_counts.no_patch += 1
                    print(f"skipped {cve.id} with no patch")
                    continue

                patch_message, diff_files = github_wrapper.get_commit_info(
                    results["owner"], results["repo"], results["patch_sha"], max_changes=50
                )

                if not diff_files:
                    extraction_counts.no_diff_files += 1
                    no_diff_files.append(cve.id)
                    print(f"skipped {cve.id} with no diff")
                    continue

                patch_summary = commit_summarizer(diff_files)
                cause_result = select_most_probable_summary(patch_message, patch_summary, sentence_scorer)

                if not cause_result:
                    print(f"No patch summary generated for {cve.id}. Using the commit message instead.")
                    cause_result = {
                        "file_name": list(diff_files.keys())[0],
                        "part_type": "commit",
                        "root_cause": patch_message,
                        "score": -1,
                    }

                row_dict = {"cve_id": cve.id, 'match_pattern': detail_type.value}
                row_dict.update(results)
                row_dict.update(details)
                row_dict.update(cause_result)
                new_rows.append(row_dict)

    with extraction_counts_path.open("w") as f:
        json_str = extraction_counts.model_dump_json(indent=2)
        f.write(json_str)

    with acceptability_score_path.open("w") as f:
        json_str = json.dumps(acceptability_scores, indent=2)
        f.write(json_str)

    new_df = pd.DataFrame(new_rows)
    new_df.to_csv(data_path / "key_details.csv", index=False)

    print("CVEs with no diff files:", no_diff_files)


if __name__ == "__main__":
    main()
