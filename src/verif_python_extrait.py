import pandas as pd

df = pd.read_parquet(
    ".data/periodes_sample.parquet"
)

print(df.shape)
print(df.head())