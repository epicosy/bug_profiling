import json
import sqlite3
import pandas as pd
from pydantic import BaseModel

from tqdm import tqdm
from os import environ
from pathlib import Path
from cpeparser import CpeParser
from packageurl import PackageURL
from typing import Dict, List, Iterator, Optional

from cpelib.types.item import CPEItem
from cpelib.types.reference import Reference

from gitlib import GitClient
from gitlib.parsers.url.base import GithubUrlParser
from gitlib.common.exceptions import GitLibException

github_token = environ.get("GITHUB_TOKEN")

if not github_token:
    raise ValueError("GITHUB_TOKEN environment variable not set")


root_path = Path(__file__).parent.parent
data_path = root_path / "data"
results_path = root_path / "results"
products_counts_path = results_path / "products_counts.json"

purl_db_path = Path("~/.purl2cpe/purl2cpe.db").expanduser()

CPE_JSON_PATH = Path("~/.cpelib/nvdcpe-2.0-chunks").expanduser()


class ProductCounts(BaseModel):
    total_cpe_items: int = 0
    total_products: int = 0
    purl_cpe_pairs: int = 0
    product_repo_pairs: int = 0
    invalid_products: int = 0
    git_products: int = 0
    git_app_products: int = 0
    repos_not_found: int = 0
    resolvable_oss_products: int = 0


# We load JSON feeds since XML feeds were deprecated
class CPEJSONLoader:
    def __init__(self, path: Path = CPE_JSON_PATH):
        self.chunk_files = sorted(path.glob("nvdcpe-2.0-chunk-*.json"))

    def __call__(self) -> Iterator[CPEItem]:
        for chunk_file in tqdm(self.chunk_files, desc="Loading CPE JSON files", total=len(self.chunk_files)):
            with chunk_file.open(mode="r") as f:
                chunk_data = json.load(f)
                total_entries = chunk_data["resultsPerPage"]

                for entry in tqdm(chunk_data["products"], total=total_entries, desc="Parsing CPE entries", leave=False):
                    yield self._parse_cpe(entry["cpe"])

    @staticmethod
    def _parse_cpe(raw_cpe: dict) -> CPEItem:
        references = []

        if "refs" in raw_cpe:
            for ref in raw_cpe["refs"]:
                tags = [ref["type"]] if "type" in ref else []
                reference = Reference(href=ref["ref"], text="", tags=tags)
                references.append(reference)

        return CPEItem(
            name=raw_cpe["cpeName"],
            title=raw_cpe["titles"][0]["title"],
            cpe=raw_cpe["cpeName"],
            deprecated=raw_cpe["deprecated"],
            references=references
        )

def get_repo_from_references(references: List[Reference]) -> tuple:
    for reference in references:
        if set(reference.tags).intersection(["Product", "Project", "Version"]):
            if "github.com" not in reference.href:
                continue

            url_parser = GithubUrlParser(reference.href)
            git_url = url_parser()

            if not git_url:
                continue

            return git_url.owner, git_url.repo

    return None, None


def get_product_label(cpe_df: pd.DataFrame) -> str:
    is_deprecated = all(cpe_df["deprecated"].tolist())
    label = None

    if is_deprecated:
        label = "deprecated"

    is_inconsistent = len(cpe_df["part"].unique()) > 1

    if is_inconsistent:
        label = "inconsistent"

    if not label:
        part = cpe_df["part"].unique()[0]

        if part == "h":
            label = "hardware"
        elif part == "o":
            label = "operating system"
        else:
            label = "application"

    return label


class ProductRepoMappingsFromPURL2CPE:
    def __init__(self, db_file: Path):
        """
        Connects to the SQLite database and retrieves all (purl, cpe) pairs.

        Args:
            db_file: Path to the SQLite database file

        Returns:
            List of (purl, cpe) tuples

        Raises:
            ValueError: If no database file is specified
        """
        if not db_file:
            raise ValueError("No database file specified.")

        conn = sqlite3.connect(db_file)
        cursor = conn.cursor()
        self.pairs = []
        self.cpe_parser = CpeParser()

        try:
            cursor.execute("SELECT purl, cpe FROM purl2cpe;")
            self.pairs = cursor.fetchall()
        except sqlite3.Error as e:
            #print(f"Error fetching data: {e}")
            raise
        finally:
            conn.close()

    def __call__(self) -> Dict[str, Dict[str, str]]:
        """
            Create a dictionary with vendor-product-purl mappings from purl-cpe pairs.
        """
        products = {}

        for purl, cpe in tqdm(self.pairs, desc="Processing purl-cpe pairs"):
            try:
                cpe_obj = self.cpe_parser.parser(cpe)
            except Exception as e:
                #print(f"Error parsing CPE: {cpe}, Error: {e}")
                continue

            try:
                purl_obj = PackageURL.from_string(purl)
            except ValueError as e:
                #print(f"Error parsing purl: {purl}, Error: {e}")
                continue

            purl_dict = purl_obj.to_dict()

            if purl_dict['type'] != 'github':
                continue

            product_id = f"{cpe_obj['vendor']}:{cpe_obj['product']}"
            products[product_id] = {
                "owner": purl_dict['namespace'], "repo": purl_dict['name'], "label": cpe_obj['part']
            }

        print(f"Found {len(products)} vendor-product-repo mappings")

        return products


class CPE2Product:
    def __init__(self, repo_mappings: dict):
        # https://nvd.nist.gov/products/cpe
        # XML file should be placed under '~/.cpelib/official-cpe-dictionary_v2.3.xml' or provide the path to the file
        self.loader = CPEJSONLoader()

        cpe_rows = []
        self.repo_mappings = repo_mappings
        print(f"Found {len(self.repo_mappings)} products linked to a GitHub repository.")

        for cpe_item in self.loader():
            cpe_dict = self.cpe_item_to_dict(cpe_item)
            cpe_rows.append(cpe_dict)

        self.cpe_df = pd.DataFrame(cpe_rows)

    def cpe_item_to_dict(self, cpe_item: CPEItem) -> dict:
        product_id = f"{cpe_item.cpe.vendor}:{cpe_item.cpe.product}"

        if cpe_item.cpe.part.value != 'h' and product_id not in self.repo_mappings:
            owner, repo = get_repo_from_references(cpe_item.references)

            if owner and repo:
                self.repo_mappings[product_id] = {
                    "owner": owner, "repo": repo
                }

        cpe_item_dict = cpe_item.cpe.model_dump()
        cpe_item_dict['deprecated'] = cpe_item.deprecated
        cpe_item_dict['part'] = cpe_item.cpe.part.value

        return cpe_item_dict

    def __call__(self) -> pd.DataFrame:
        new_rows = []
        vendor_product_groups = self.cpe_df.groupby(["vendor", "product"])

        for group, rows in tqdm(vendor_product_groups, total=len(vendor_product_groups), desc="Processing products"):
            vendor, product = group
            product_id = f"{vendor}:{product}"
            row = {"id": f"{vendor}:{product}", "vendor": vendor, "product": product}

            if product_id in self.repo_mappings:
                row.update(self.repo_mappings[product_id])

            label = get_product_label(rows)
            row["label"] = label

            new_rows.append(row)

        product_df = pd.DataFrame(new_rows)

        return product_df


class GithubRepoValidator:
    def __init__(self, cache_df_path: Path = data_path / "oss_products.csv"):
        self.client = GitClient(github_token)
        self.rate_limit_reached = False
        self.cache = {}
        self.repos = {}
        self.commits = {}
        self.not_found = []

        if cache_df_path.exists():
            cache_df = pd.read_csv(cache_df_path)
            print(f"Loaded {len(cache_df)} rows from cache.")
            self.not_found = cache_df[cache_df["not_found"]].apply(lambda x: f"{x['owner']}/{x['repo']}", axis=1).to_list()
            print(f"Found {len(self.not_found)} repos not found in GitHub.")
            cache_df = cache_df[~cache_df["not_found"]]

            for (owner, owner_id), rows in cache_df.groupby(["owner", "owner_id"]):
                self.cache[owner] = {"id": owner_id, "repos": {}}
                for _, row in rows.iterrows():
                    self.cache[owner]["repos"][row["repo"]] = row["repo_id"]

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


def main():
    products_counts = ProductCounts()
    github_validator = GithubRepoValidator()
    product_repo_mapper = ProductRepoMappingsFromPURL2CPE(purl_db_path)
    products_counts.purl_cpe_pairs = len(product_repo_mapper.pairs)
    repo_mappings = product_repo_mapper()

    cpe2product = CPE2Product(repo_mappings)
    products_counts.total_cpe_items = len(cpe2product.cpe_df)
    products_counts.product_repo_pairs = len(cpe2product.repo_mappings)

    products_df = cpe2product()
    products_counts.total_products = len(products_df)

    invalid_products = products_df[products_df['label'].isin(["deprecated", "inconsistent"])]
    products_counts.invalid_products = len(invalid_products)
    print(f"Found {products_counts.invalid_products} invalid products.")
    invalid_products.to_csv(data_path / "invalid_products.csv", index=False)

    git_products_df = products_df[~products_df["repo"].isna()]
    products_counts.git_products = len(git_products_df)
    print(f"Found {products_counts.git_products} products with a GitHub repository.")
    git_app_products_df = git_products_df[git_products_df["label"] == "application"]
    products_counts.git_app_products = len(git_app_products_df)
    print(f"Found {products_counts.git_app_products} application products with a GitHub repository.")
    del git_app_products_df["label"]

    new_rows = []

    for i, row in tqdm(git_app_products_df.iterrows(), total=len(git_app_products_df), desc="Getting owner/repo IDs"):
        new_row = row.to_dict()
        owner_id, repo_id = github_validator(row["owner"], row["repo"])
        new_row["owner_id"] = owner_id
        new_row["repo_id"] = repo_id
        new_row["not_found"] = repo_id is None
        new_rows.append(new_row)

    oss_products = pd.DataFrame(new_rows)
    products_counts.repos_not_found = len(github_validator.not_found)
    print(f"{products_counts.repos_not_found} repos not found in GitHub.")
    resolvable_oss_products = oss_products[~oss_products["not_found"]]
    products_counts.resolvable_oss_products = len(resolvable_oss_products)
    print(f"Found {products_counts.resolvable_oss_products} application products with a resolvable GitHub repository.")
    oss_products.to_csv(data_path / "oss_products.csv", index=False)

    with products_counts_path.open("w") as f:
        json_str = products_counts.model_dump_json(indent=2)
        f.write(json_str)


if __name__ == "__main__":
    main()