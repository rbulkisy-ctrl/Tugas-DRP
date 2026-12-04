from pathlib import Path
import pandas as pd

pd.set_option("display.max_columns", None)
pd.set_option("display.width", 1000)

folder = Path(__file__).parent
df = pd.read_csv(folder / "videos-stats.csv", on_bad_lines="skip")

df.columns = df.columns.str.replace(";", "", regex=False).str.strip()
df = df.dropna(subset=["Title", "Video ID"]).drop_duplicates(subset=["Video ID"], keep="first").copy()

for col in ["Title", "Video ID", "Published At", "Keyword"]:
    if col in df.columns:
        df[col] = (
            df[col]
            .astype(str)
            .str.replace(r'[;"]+', "", regex=True)
            .str.replace(r"\s+", " ", regex=True)
            .str.strip()
        )

if "Keyword" in df.columns:
    df["Keyword"] = df["Keyword"].str.lower()

if "Views" in df.columns:
    df["Views"] = df["Views"].astype(str).str.replace(";", "", regex=False).str.strip()

df = df.reset_index(drop=True)
df.to_csv(folder / "standarisasi_teks.csv", index=False)

print(f"Berhasil! Total baris bersih: {len(df)}")
print(df.head(10).to_string(index=False))
