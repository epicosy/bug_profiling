import pandas as pd

dataset_path = '~/projects/phd_thesis/data/chapter_2/dataset.csv'

df = pd.read_csv(dataset_path)

sample_df = df.sample(n=16, random_state=42)

print("Cases for inter-rate Reviewing", sample_df["cve_id"].to_list())

columns = [
    'cve_id',
    'cwe_id',
    'patch_url',
    'file_path',
    'line_number',
    'cause',
    'operation',
    'error',
    'failure',
    'cause_comment',
    'operation_comment',
    'error_comment',
    'failure_comment',
    'notes'
]

labels_df = pd.DataFrame(columns=columns)

# populate only cve_id from sampled data
labels_df['cve_id'] = sample_df['cve_id'].values
labels_df['cwe_id'] = sample_df['cwe_id'].values
labels_df['patch_url'] = sample_df['patch_url'].values
labels_df['file_path'] = sample_df['file'].values
labels_df = labels_df[labels_df['cve_id'] != "CVE-2021-33391"]
labels_df.to_csv('inter_rater_review/labels_template.csv', index=False)
