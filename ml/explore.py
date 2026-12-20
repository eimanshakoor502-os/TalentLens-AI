from datasets import load_dataset

print("Downloading dataset...")
dataset = load_dataset("batuhanmtl/job_resume_fit")

print("\n--- Dataset structure ---")
print(dataset)

split = list(dataset.keys())[0]
data = dataset[split]

print("\n--- Columns ---")
print(data.column_names)

print("\n--- First example ---")
for key, value in data[0].items():
    text = str(value)
    print(f"{key}: {text[:200]}")

df = data.to_pandas()
df.to_csv("dataset/resume_job_fit.csv", index=False)
print("\nSaved to dataset/resume_job_fit.csv")
print("Total rows:", len(df))