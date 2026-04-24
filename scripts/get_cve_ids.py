import pandas as pd

from tqdm import tqdm
from pathlib import Path
from typing import Optional
from pydantic import BaseModel

from nvdutils.common.constants import DEFAULT_START_YEAR, DEFAULT_END_YEAR
from nvdutils.models import Configurations
from nvdutils.models.cve import CVETags
from nvdutils.models.metrics import Metrics
from nvdutils.models.weaknesses import Weaknesses as Weaknesses

from nvdutils.common.enums.cve import Status
from nvdutils.loaders.json.yearly import JSONYearlyLoader


class CVECounts(BaseModel):
    total: int = 0
    invalid: int = 0
    incomplete: int = 0
    has_no_valid_products: int = 0
    has_no_valid_weakness: int = 0
    cvss_v3_inconsistent: int = 0
    valid_cvss: int = 0
    is_remote: int = 0
    is_local: int = 0
    is_adjacent: int = 0
    is_physical: int = 0
    no_privileges: int = 0
    low_privileges: int = 0
    high_privileges: int = 0
    no_user_int: int = 0
    low_complexity: int = 0
    no_scope: int = 0
    low_severity: int = 0
    medium_severity: int = 0
    high_severity: int = 0
    critical_severity: int = 0
    is_multi_part: int = 0
    affects_app: int = 0
    in_oss_prod: int = 0


root_path = Path(__file__).parent.parent
data_path = root_path / "data"
results_path = root_path / "results"

output_file_path = data_path / "cve_ids.csv"
cve_counts_path = results_path / "cve_counts.json"


class CVESelector:
    def __init__(self, cwe_ids: list = None, invalid_products: list = None, oss_products: list = None) -> None:
        self.cwe_ids = cwe_ids if cwe_ids else []
        self.invalid_products = invalid_products if invalid_products else []
        self.oss_products = oss_products if oss_products else []
        print(f"Loaded {len(self.oss_products)} OSS products")

        self.cve_counts = CVECounts()

    def __call__(self, nvd_data_path: Path) -> pd.DataFrame:
        rows = []

        for year in range(DEFAULT_START_YEAR, DEFAULT_END_YEAR + 1):
            cve_loader = JSONYearlyLoader(verbose=True, start=year, end=year)
            entries = cve_loader.load(Path("~/.nvdutils/nvd-json-data-feeds"), include_subdirectories=True)
            self.cve_counts.total += len(entries)

            for entry in tqdm(entries, total=len(entries), desc="Parsing CVEs"):
                if not self.has_valid_status(entry.status):
                    continue

                if not self.has_valid_tags(entry.tags):
                    continue

                configs_info = self.get_configs_info(entry.configurations)

                if not configs_info:
                    continue

                if not configs_info["has_valid_prods"]:
                    self.cve_counts.has_no_valid_products += 1
                    continue

                if not self.has_valid_weakness(entry.weaknesses):
                    continue

                if not self.has_valid_metrics(entry.metrics):
                    continue

                if configs_info["is_multi_part"]:
                    self.cve_counts.is_multi_part += 1
                    continue

                if not configs_info["affects_app"]:
                    continue

                self.cve_counts.affects_app += 1

                if not configs_info["in_oss_prod"]:
                    continue

                self.cve_counts.in_oss_prod += 1
                row = {'cve_id': entry.id}
                del configs_info["has_valid_prods"]
                row.update(configs_info)
                rows.append(row)

            print(year, self.cve_counts.model_dump_json())

        _df = pd.DataFrame(rows)
        print(f"Found {len(_df)} CVEs")

        with cve_counts_path.open("w") as f:
            json_str = self.cve_counts.model_dump_json(indent=2)
            f.write(json_str)

        return _df

    def has_valid_metrics(self, metrics: Metrics) -> bool:
        if len(metrics.cvss_v3) == 0:
            self.cve_counts.incomplete += 1
            return False

        inconsistency_score = metrics.get_cvss_v3_inconsistency_score()

        if inconsistency_score and inconsistency_score > 0:
            self.cve_counts.cvss_v3_inconsistent += 1
            return False

        metrics.cvss_v3.sort(key=lambda cvss: cvss.metrics_type.value)
        cvss_v3 = metrics.cvss_v3[0]
        self.cve_counts.valid_cvss += 1

        if cvss_v3.attack_vector == "NETWORK":
            self.cve_counts.is_remote += 1
        elif cvss_v3.attack_vector == "ADJACENT_NETWORK":
            self.cve_counts.is_adjacent += 1
            return False
        elif cvss_v3.attack_vector == "LOCAL":
            self.cve_counts.is_local += 1
            return False
        else:
            self.cve_counts.is_physical += 1
            return False

        if cvss_v3.user_interaction == "REQUIRED":
            return False

        self.cve_counts.no_user_int += 1

        if cvss_v3.privileges_required == "NONE":
            self.cve_counts.no_privileges += 1
        elif cvss_v3.privileges_required == "LOW":
            self.cve_counts.low_privileges += 1
            return False
        else:
            self.cve_counts.high_privileges += 1
            return False

        if cvss_v3.attack_complexity == "HIGH":
            return False

        self.cve_counts.low_complexity += 1

        if cvss_v3.scope == "CHANGED":
            return False

        self.cve_counts.no_scope += 1

        if cvss_v3.base_severity == "LOW":
            self.cve_counts.low_severity += 1
            return False
        elif cvss_v3.base_severity == "MEDIUM":
            self.cve_counts.medium_severity += 1
            return False
        elif cvss_v3.base_severity == "HIGH":
            self.cve_counts.high_severity += 1
            return False
        else:
            self.cve_counts.critical_severity += 1

        return True

    def has_valid_status(self, status: Status) -> bool:
        if status == Status.REJECTED:
            self.cve_counts.invalid += 1
            return False

        if status in [Status.DEFERRED, Status.RECEIVED, Status.UNDERGOING_ANALYSIS, Status.AWAITING_ANALYSIS]:
            self.cve_counts.incomplete += 1
            return False

        return True

    def has_valid_tags(self, tags: CVETags) -> bool:
        if len(tags.unique(True).intersection(["disputed", "unsupported-when-assigned"])) > 0:
            self.cve_counts.invalid += 1
            return False

        return True

    def has_valid_weakness(self, weaknesses: Weaknesses) -> bool:
        if len(weaknesses) == 0:
            self.cve_counts.incomplete += 1
            return False

        for weakness in weaknesses:
            for cwe_id in weakness.ids:
                if cwe_id in self.cwe_ids:
                    return True

        self.cve_counts.has_no_valid_weakness += 1

        return False

    def get_configs_info(self, configurations: Configurations) -> Optional[dict]:
        valid_products = []
        vuln_parts = set()
        oss_products = set()

        if len(configurations.vulnerable_products) == 0:
            self.cve_counts.has_no_valid_products += 1
            return None

        for vuln_prod in configurations.vulnerable_products:
            vuln_parts.add(vuln_prod.part.value)
            product_id = f"{vuln_prod.vendor}:{vuln_prod.name}"

            if product_id in self.invalid_products:
                continue

            if product_id in self.oss_products:
                oss_products.add(product_id)

            valid_products.append(vuln_prod)

        return {
            "has_valid_prods": len(valid_products) > 0,
            "in_oss_prod": len(oss_products) > 0,
            "is_multi_prod": len(configurations.vulnerable_products) > 1,
            "affects_app": "a" in vuln_parts,
            "is_multi_part": len(vuln_parts) > 1
        }


def main():
    cwe_ids = pd.read_csv(data_path / "cwe_ids.csv")['cwe_id'].to_list()
    print(f"Loaded {len(cwe_ids)} CWE IDs")
    invalid_products = pd.read_csv(data_path / "invalid_products.csv")
    print(f"Loaded {len(invalid_products)} invalid products")
    oss_products = pd.read_csv(data_path / "oss_products.csv")
    oss_products = oss_products[~oss_products["not_found"]]
    print(f"Loaded {len(oss_products)} OSS products")

    cve_selector = CVESelector(
        cwe_ids = cwe_ids,
        invalid_products = invalid_products["id"].unique().tolist(),
        oss_products = oss_products["id"].unique().tolist()
    )

    if output_file_path.exists():
        df = pd.read_csv(output_file_path)
    else:
        df = cve_selector(nvd_data_path=Path("~/.nvdutils/nvd-json-data-feeds"))
        df.to_csv(output_file_path, index=False)


if __name__ == "__main__":
    main()
