import pandas as pd

df = pd.read_csv("data/processed/appartements_clean.csv")

# ---------- 1. Gouvernorats ----------
print("===== GOUVERNORATS =====")
print(f"Valeurs différentes : {df['governorate'].nunique()}")
print(df["governorate"].value_counts().to_string())

# ---------- 2. Doublons de contenu ----------
print("\n===== DOUBLONS =====")
key = ["title_norm", "price", "governorate"]
dup = df[df.duplicated(subset=key, keep=False)]
print(f"Annonces concernées : {len(dup)}")
print(f"Annonces en trop : {df.duplicated(subset=key).sum()}")
print(dup.sort_values(key)[["title", "price", "governorate"]].head(12).to_string())

# ---------- 3. Prix au m² des ventes ----------
print("\n===== PRIX AU M² (VENTES) =====")
sales = df[(df["transaction"] == "vente") & df["price_m2"].notna()]
print(sales["price_m2"].describe().round(0))
print("\nLes 5 plus bas :")
print(sales.nsmallest(5, "price_m2")[["title", "price", "surface", "price_m2"]].to_string())
print("\nLes 5 plus hauts :")
print(sales.nlargest(5, "price_m2")[["title", "price", "surface", "price_m2"]].to_string())