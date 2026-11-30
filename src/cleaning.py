import re
import unicodedata

import pandas as pd

from features import find_rooms, find_surface

# ---------- Configuration ----------

INPUT_FILE = "data/raw/appartements.csv"
OUTPUT_FILE = "data/processed/appartements_clean.csv"

RENT = r"\blou(?:e|er)\b|location|loyer|للكراء|كراء|للايجار|for rent"
SALE = r"a\s*vendre|vente|للبيع|for sale"
DEMAND = r"\b(?:je\s+)?(?:re)?cherche\b|\bachat\b"
SHORT_TERM = r"par\s+(?:jour|nuit)|nuitee|\bla\s+nuit\b"
NOT_APARTMENT = r"\b(?:villa|maison|depot|bureau|immeuble|local|terrain)\b"
VILLA_FLOOR = r"etage\s+(?:de\s+|d\W*une?\s+)villa"

SALE_MIN, SALE_MAX = 30_000, 3_000_000
RENT_MIN, RENT_MAX = 100, 20_000
MAX_ROOMS = 5
PRICE_M2_MIN, PRICE_M2_MAX = 500, 10_000                              # NOUVEAU
DUPLICATE_KEY = ["text", "price", "governorate"]                      # NOUVEAU


# ---------- Fonctions ----------

def normalize_text(text):
    """Supprime les lettres stylisées, les accents et les majuscules."""
    text = unicodedata.normalize("NFKC", text)
    text = unicodedata.normalize("NFKD", text)
    text = "".join(c for c in text if not unicodedata.combining(c))
    return text.lower()


def classify_transaction(row):
    """Renvoie 'vente', 'location', 'demande' ou 'inconnu'.
    Priorité : titre, puis texte complet, puis prix."""
    title = row["title_norm"]
    text = row["text"]
    price = row["price"]

    if re.search(DEMAND, title):
        return "demande"

    title_rent = re.search(RENT, title) is not None
    title_sale = re.search(SALE, title) is not None
    if title_rent and not title_sale:
        return "location"
    if title_sale and not title_rent:
        return "vente"

    text_rent = re.search(RENT, text) is not None
    text_sale = re.search(SALE, text) is not None
    if text_rent and not text_sale:
        return "location"
    if text_sale and not text_rent:
        return "vente"

    if price >= 50_000:
        return "vente"
    if 100 <= price <= 20_000:
        return "location"
    return "inconnu"


def fix_sale_price(row):
    """Les vendeurs tapent souvent le prix en milliers (250 = 250 000 DT)."""
    if row["transaction"] == "vente" and 100 <= row["price"] <= 1000:
        return row["price"] * 1000
    return row["price"]


def extract_rooms(row):
    """Cherche le nombre de pièces dans le titre, puis dans le texte complet."""
    rooms = find_rooms(row["title_norm"])
    if not rooms:
        rooms = find_rooms(row["text"])
    return rooms


def extract_surface(row):
    """Cherche la surface dans le titre, puis dans le texte complet."""
    surface = find_surface(row["title_norm"])
    if surface is None:
        surface = find_surface(row["text"])
    return surface


# ---------- Programme principal ----------

df = pd.read_csv(INPUT_FILE)
print(f"Annonces brutes : {len(df)}")

# 1. Normalisation du texte et des lieux
df["text"] = df["title"].fillna("") + " " + df["description"].fillna("")
df["text"] = df["text"].apply(normalize_text)
df["title_norm"] = df["title"].fillna("").apply(normalize_text)
df["governorate"] = df["governorate"].str.strip().str.title()          # NOUVEAU
df["delegation"] = df["delegation"].str.strip().str.title()            # NOUVEAU

# 2. Vente ou location
df["transaction"] = df.apply(classify_transaction, axis=1)
df = df[df["transaction"].isin(["vente", "location"])]
print(f"Après classification vente/location : {len(df)}")

# 3. Correction et filtrage des prix
df["price"] = df.apply(fix_sale_price, axis=1)

sale_ok = (df["transaction"] == "vente") & df["price"].between(SALE_MIN, SALE_MAX)
rent_ok = (df["transaction"] == "location") & df["price"].between(RENT_MIN, RENT_MAX)
df = df[sale_ok | rent_ok]
print(f"Après filtrage des prix : {len(df)}")

# 4. Doublons de contenu                                               # NOUVEAU
df = df.drop_duplicates(subset=DUPLICATE_KEY)                           # NOUVEAU
print(f"Après suppression des doublons de contenu : {len(df)}")         # NOUVEAU

# 5. Exclusion des locations courte durée et des autres biens
df = df[~df["text"].str.contains(SHORT_TERM, regex=True)]
print(f"Après exclusion des locations courte durée : {len(df)}")

df["is_villa_floor"] = df["title_norm"].str.contains(VILLA_FLOOR, regex=True)
not_apartment = df["title_norm"].str.contains(NOT_APARTMENT, regex=True)
df = df[~not_apartment | df["is_villa_floor"]]
print(f"Après exclusion des biens qui ne sont pas des appartements : {len(df)}")
print(f"  dont étages de villa : {df['is_villa_floor'].sum()}")

# 6. Nombre de pièces
rooms_found = df.apply(extract_rooms, axis=1)
df = df[rooms_found.apply(len) <= 1]
rooms_found = rooms_found[df.index]
print(f"Après exclusion des annonces à plusieurs biens : {len(df)}")

df["rooms"] = rooms_found.apply(lambda r: r[0] if len(r) == 1 else None)
df = df[df["rooms"].isna() | (df["rooms"] <= MAX_ROOMS)]
print(f"Après filtrage des pièces (≤ S+{MAX_ROOMS}) : {len(df)}")
print(f"  dont sans nombre de pièces : {df['rooms'].isna().sum()}")

# 7. Surface et prix au m²
df["surface"] = df.apply(extract_surface, axis=1)
df["price_m2"] = df["price"] / df["surface"]

is_sale = df["transaction"] == "vente"                                              # NOUVEAU
bad_m2 = is_sale & df["price_m2"].notna() & ~df["price_m2"].between(PRICE_M2_MIN, PRICE_M2_MAX)  # NOUVEAU
df.loc[bad_m2, ["surface", "price_m2"]] = None                                      # NOUVEAU
print(f"Surfaces incohérentes annulées : {bad_m2.sum()}")                           # NOUVEAU

print(f"Surface trouvée : {df['surface'].notna().sum()} / {len(df)}")
print(f"Prix médian au m² (ventes) : {df.loc[is_sale, 'price_m2'].median():.0f} DT")

# 8. Résumé et sauvegarde
print(df["transaction"].value_counts())

df.to_csv(OUTPUT_FILE, index=False, encoding="utf-8-sig")
print(f"Sauvegardé dans {OUTPUT_FILE}")