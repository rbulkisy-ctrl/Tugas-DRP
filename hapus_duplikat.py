import pandas as pd

pd.set_option("display.max_columns", None)
pd.set_option("display.width", 1000)

# Baca dataset
df = pd.read_csv("videos-stats.csv", on_bad_lines="skip")

total_baris, total_kolom = df.shape
