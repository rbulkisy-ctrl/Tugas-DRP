import pandas as pd

pd.set_option("display.max_columns", None)
pd.set_option("display.width", 1000)

# Baca dataset
df = pd.read_csv("videos-stats.csv", on_bad_lines="skip")

total_baris, total_kolom = df.shape

# ==========================================
# 1. TABEL CEK JUMLAH, KOSONG & PENULISAN PER KOLOM
# ==========================================
baris_terisi = []
kosong_jml = []
kosong_pct = []
unik_jml = []
spasi_ujung = []
spasi_ganda = []
karakter_aneh = []

for col in df.columns:
    s_non_null = df[col].dropna()
    s_str = s_non_null.astype(str)

    n_kosong = int(df[col].isna().sum())
    pct_kosong = (n_kosong / total_baris * 100) if total_baris > 0 else 0

    baris_terisi.append(int(s_non_null.count()))
    kosong_jml.append(n_kosong)
    kosong_pct.append(f"{pct_kosong:.1f}%")
    unik_jml.append(int(s_non_null.nunique()))

    # Cek penulisan: spasi di awal/akhir, spasi ganda, dan tanda ';' atau '"' berlebih
    spasi_ujung.append(int((s_str != s_str.str.strip()).sum()))
    spasi_ganda.append(int(s_str.str.contains(r"\s{2,}", regex=True).sum()))
    karakter_aneh.append(int(s_str.str.contains(r'[;"]{2,}|;+$', regex=True).sum()))

tabel_kesehatan = pd.DataFrame({
    "Kolom": df.columns,
    "Tipe": df.dtypes.astype(str).values,
    "Terisi": baris_terisi,
    "Kosong": kosong_jml,
    "% Kosong": kosong_pct,
    "Unik": unik_jml,
    "Spasi Ujung": spasi_ujung,
    "Spasi Ganda": spasi_ganda,
    "Tanda Aneh": karakter_aneh,
})

print("=== 1. CEK JUMLAH, KOSONG & PENULISAN PER KOLOM ===")
print(tabel_kesehatan.to_string(index=False))

# ==========================================
# 2. TABEL CEK DUPLIKAT DATA
# ==========================================
duplikat_semua = int(df.duplicated().sum())
duplikat_id = int(df.duplicated(subset=["Video ID"]).sum()) if "Video ID" in df.columns else 0
duplikat_judul = int(df.duplicated(subset=["Title"]).sum()) if "Title" in df.columns else 0

tabel_duplikat = pd.DataFrame({
    "Kriteria Duplikat": [
        "Semua kolom sama persis",
        "Berdasarkan Video ID",
        "Berdasarkan Title (Judul)",
    ],
    "Jumlah Duplikat": [duplikat_semua, duplikat_id, duplikat_judul],
    "Persentase": [
        f"{duplikat_semua / total_baris * 100:.2f}%",
        f"{duplikat_id / total_baris * 100:.2f}%",
        f"{duplikat_judul / total_baris * 100:.2f}%",
    ],
})

print("\n=== 2. CEK DUPLIKAT DATA ===")
print(tabel_duplikat.to_string(index=False))

# ==========================================
# 3. RINGKASAN KESEHATAN DATASET SECARA UMUM
# ==========================================
ringkasan_umum = pd.DataFrame({
    "Indikator": [
        "Total Baris",
        "Total Kolom",
        "Baris Kosong Seluruh Kolom",
        "Total Sel Kosong (NaN)",
        "Duplikat Persis (All Columns)",
        "Duplikat Video ID",
    ],
    "Jumlah": [
        total_baris,
        total_kolom,
        int(df.isna().all(axis=1).sum()),
        int(df.isna().sum().sum()),
        duplikat_semua,
        duplikat_id,
    ],
})

print("\n=== 3. RINGKASAN UMUM ===")
print(ringkasan_umum.to_string(index=False))
