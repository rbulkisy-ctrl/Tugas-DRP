import os
import re
import pandas as pd

# Pengaturan tampilan tabel di terminal agar tidak terpotong
pd.set_option("display.max_columns", None)
pd.set_option("display.max_rows", None)
pd.set_option("display.width", 1000)
pd.set_option("display.float_format", lambda x: f"{x:,.2f}")

# ==============================================================================
# 0. TUJUAN ANALISIS & FOLDER OUTPUT
# ==============================================================================
# Tujuan Dashboard: Menganalisis performa Views, Likes, dan Comments berdasarkan
# Keyword serta tren publikasi video per bulan/tahun untuk visualisasi dashboard.

FOLDER_OUTPUT = "output_analisis"
os.makedirs(FOLDER_OUTPUT, exist_ok=True)

# ==============================================================================
# 1. PERSIAPAN & PEMBERSIHAN DATA
# ==============================================================================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FILE_INPUT = os.path.join(BASE_DIR, "videos-stats.csv")

with open(FILE_INPUT, "r", encoding="utf-8", errors="replace") as f:
    lines = f.readlines()

raw_body = "".join(lines[1:])
cleaned_body = raw_body.replace(";;;;", "").replace(";;", "").replace('""', '"')

pattern = re.compile(
    r'(?:^|\n)"?(\d+),(.+?),([A-Za-z0-9_-]+),(\d{4}-\d{2}-\d{2}),([a-zA-Z0-9_-]+),([0-9.]+),([0-9.]+),([0-9.]+)"?;?'
)
matches = pattern.findall(cleaned_body)

df = pd.DataFrame(
    matches,
    columns=["Row_Idx", "Title", "Video ID", "Published At", "Keyword", "Likes", "Comments", "Views"]
)

for col in ["Likes", "Comments", "Views"]:
    df[col] = pd.to_numeric(df[col], errors="coerce")

df["Published At"] = pd.to_datetime(df["Published At"], errors="coerce")
df = df.dropna(subset=["Published At", "Views", "Likes", "Comments"]).copy()
df = df.drop_duplicates(subset=["Video ID"]).reset_index(drop=True)

# ==============================================================================
# 2. PEMETAAN KOLOM
# ==============================================================================
kolom_waktu = "Published At"
kolom_angka = ["Likes", "Comments", "Views"]
kolom_kategori = ["Keyword"]
kolom_identitas = ["Video ID", "Title"]

pemetaan_df = pd.DataFrame({
    "Peran": ["Waktu", "Angka", "Kategori", "Identitas"],
    "Nama_Kolom": [
        kolom_waktu,
        ", ".join(kolom_angka),
        ", ".join(kolom_kategori),
        ", ".join(kolom_identitas)
    ]
})
pemetaan_df.to_csv(os.path.join(FOLDER_OUTPUT, "01_pemetaan_kolom.csv"), index=False)

# ==============================================================================
# 3. KOLOM TURUNAN WAKTU
# ==============================================================================
df["Tahun"] = df[kolom_waktu].dt.year
df["Bulan"] = df[kolom_waktu].dt.month
df["Periode_Bulan"] = df[kolom_waktu].dt.to_period("M").astype(str)
df["Kuartal"] = "Q" + df[kolom_waktu].dt.quarter.astype(str)

# ==============================================================================
# 4. PERHITUNGAN KPI
# ==============================================================================
total_views = df["Views"].sum()
total_likes = df["Likes"].sum()
total_comments = df["Comments"].sum()
rata_views = df["Views"].mean()
jumlah_video_unik = df["Video ID"].nunique()

kpi_df = pd.DataFrame({
    "KPI": [
        "Total Views",
        "Total Likes",
        "Total Comments",
        "Rata-rata Views per Video",
        "Jumlah Video Unik"
    ],
    "Nilai": [
        total_views,
        total_likes,
        total_comments,
        round(rata_views, 2),
        jumlah_video_unik
    ]
})
kpi_df.to_csv(os.path.join(FOLDER_OUTPUT, "02_kpi_ringkasan.csv"), index=False)

# ==============================================================================
# 5. PENGELOMPOKAN (GROUPING) BERDASARKAN KATEGORI (KEYWORD)
# ==============================================================================
grouping_keyword = (
    df.groupby("Keyword", as_index=False)
    .agg(
        Jumlah_Video=("Video ID", "nunique"),
        Total_Views=("Views", "sum"),
        Rata_Rata_Views=("Views", "mean"),
        Total_Likes=("Likes", "sum"),
        Rata_Rata_Likes=("Likes", "mean"),
        Total_Comments=("Comments", "sum"),
        Rata_Rata_Comments=("Comments", "mean")
    )
    .sort_values(by="Total_Views", ascending=False)
)
grouping_keyword.to_csv(os.path.join(FOLDER_OUTPUT, "03_grouping_keyword.csv"), index=False)

# ==============================================================================
# 6. ANALISIS TREN, PERTUMBUHAN & PERINGKAT
# ==============================================================================
tren_bulanan = (
    df.groupby("Periode_Bulan", as_index=False)
    .agg(
        Jumlah_Video=("Video ID", "nunique"),
        Total_Views=("Views", "sum"),
        Total_Likes=("Likes", "sum"),
        Total_Comments=("Comments", "sum")
    )
    .sort_values(by="Periode_Bulan")
)
tren_bulanan["Pertumbuhan_Views_%"] = (tren_bulanan["Total_Views"].pct_change() * 100).round(2)
tren_bulanan.to_csv(os.path.join(FOLDER_OUTPUT, "04_tren_bulanan.csv"), index=False)

tren_tahunan = (
    df.groupby("Tahun", as_index=False)
    .agg(
        Jumlah_Video=("Video ID", "nunique"),
        Total_Views=("Views", "sum"),
        Total_Likes=("Likes", "sum"),
        Total_Comments=("Comments", "sum")
    )
    .sort_values(by="Tahun")
)
tren_tahunan["Pertumbuhan_Tahunan_%"] = (tren_tahunan["Total_Views"].pct_change() * 100).round(2)
tren_tahunan.to_csv(os.path.join(FOLDER_OUTPUT, "05_pertumbuhan_tahunan.csv"), index=False)

peringkat_keyword = grouping_keyword[["Keyword", "Total_Views", "Jumlah_Video"]].copy()
peringkat_keyword["Porsi_Views_%"] = ((peringkat_keyword["Total_Views"] / total_views) * 100).round(2)
peringkat_keyword["Peringkat"] = range(1, len(peringkat_keyword) + 1)
peringkat_keyword = peringkat_keyword[["Peringkat", "Keyword", "Jumlah_Video", "Total_Views", "Porsi_Views_%"]]
peringkat_keyword.to_csv(os.path.join(FOLDER_OUTPUT, "06_peringkat_porsi_keyword.csv"), index=False)

top_videos = (
    df.sort_values(by="Views", ascending=False)
    [["Video ID", "Title", "Keyword", "Tahun", "Views", "Likes", "Comments"]]
    .head(20)
)
top_videos.to_csv(os.path.join(FOLDER_OUTPUT, "07_top_20_video_views.csv"), index=False)

pivot_tahun_keyword = pd.pivot_table(
    df,
    values="Views",
    index="Keyword",
    columns="Tahun",
    aggfunc="sum",
    fill_value=0
).reset_index()
pivot_tahun_keyword.to_csv(os.path.join(FOLDER_OUTPUT, "08_pivot_keyword_tahun.csv"), index=False)

# ==============================================================================
# 7. TAMPILKAN TABEL DI TERMINAL
# ==============================================================================
print("\n=== 1. PEMETAAN KOLOM ===")
print(pemetaan_df.to_string(index=False))

print("\n=== 2. KPI RINGKASAN ===")
print(kpi_df.to_string(index=False))

print("\n=== 3. GROUPING KEYWORD (TERBESAR KE TERKECIL) ===")
print(grouping_keyword.to_string(index=False))

print("\n=== 4. PERTUMBUHAN TAHUNAN ===")
print(tren_tahunan.to_string(index=False))

print("\n=== 5. PERINGKAT & PORSI KEYWORD ===")
print(peringkat_keyword.to_string(index=False))

print("\n=== 6. TOP 10 VIDEO VIEWS TERTINGGI ===")
print(top_videos.head(10).to_string(index=False))