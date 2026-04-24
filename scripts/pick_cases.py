import pandas as pd

dataset_path = '~/projects/phd_thesis/data/chapter_2/dataset.csv'

df = pd.read_csv(dataset_path)

sample_df = df.sample(n=10, random_state=42)

print("Cases for inter-rate Reviewing", sample_df["cve_id"].to_list())

columns = [
    'cve_id',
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
labels_df.to_csv('inter_rater_review/labels_template.csv', index=False)
