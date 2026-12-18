import pandas as pd

from pathlib import Path
from sklearn.metrics import cohen_kappa_score, accuracy_score

root_path = Path(__file__).parent.parent.parent
data_path = root_path / "data"

annotator_irr_labels_path = data_path / "annotator_irr_labels.csv"
reviewer_irr_labels_path = data_path / "reviewer_irr_labels.csv"

annotator_df = pd.read_csv(annotator_irr_labels_path)
annotator_df = annotator_df[["cve_id", "cause", "operation"]]

# Load the file
reviewer_df = pd.read_csv(reviewer_irr_labels_path)

# Clean obvious missing values
#df = df.replace(r'^\s*$', pd.NA, regex=True)
reviewer_df = reviewer_df[reviewer_df["cve_id"] != "CVE-2021-33391"] # drop demo case
#reviewer_df = reviewer_df[["cve_id", "cause", "operation"]]
reviewer_df = reviewer_df[["cve_id", "cause", "operation"]]

df = pd.merge(
    annotator_df, reviewer_df, on=["cve_id"], suffixes=("_r1", "_r2")
)

print(df)

required = ["cause_r1", "cause_r2", "operation_r1", "operation_r2"]
missing = [c for c in required if c not in df.columns]

if missing:
    raise ValueError(
        f"Missing columns: {missing}. "
        "You need two rater columns per attribute to compute Cohen's kappa."
    )

def compute_stats(y1, y2, label_name):
    mask = y1.notna() & y2.notna()
    y1 = y1[mask].astype(str).str.strip()
    y2 = y2[mask].astype(str).str.strip()

    kappa = cohen_kappa_score(y1, y2)
    raw_agreement = accuracy_score(y1, y2)

    print(f"{label_name}:")
    print(f"  N = {len(y1)}")
    print(f"  Cohen's kappa = {kappa:.4f}")
    print(f"  Raw agreement = {raw_agreement:.4f} ({raw_agreement*100:.2f}%)")
    print()

    return kappa, raw_agreement, len(y1)

cause_kappa, cause_agree, n_cause = compute_stats(df["cause_r1"], df["cause_r2"], "cause")
operation_kappa, operation_agree, n_operation = compute_stats(df["operation_r1"], df["operation_r2"], "operation")
