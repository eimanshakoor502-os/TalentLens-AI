import pandas as pd

df = pd.read_csv("dataset/resume_job_fit.csv")

lines = []
lines.append(f"Shape: {df.shape}")

lines.append("\n--- COLUMNS (name | type | missing) ---")
for col in df.columns:
    lines.append(f"{col} | {df[col].dtype} | missing: {df[col].isna().sum()}")

lines.append("\n--- TEXT COLUMNS (avg characters) ---")
for col in df.columns:
    if not pd.api.types.is_numeric_dtype(df[col]):
        avg_len = df[col].astype(str).str.len().mean()
        lines.append(f"{col}: {avg_len:.0f}")

lines.append("\n--- SAMPLE (first row, first 150 chars) ---")
for col in df.columns:
    lines.append(f"{col}: {str(df[col].iloc[0])[:150]}")

report = "\n".join(lines)
print(report)

with open("data_report.txt", "w", encoding="utf-8") as f:
    f.write(report)