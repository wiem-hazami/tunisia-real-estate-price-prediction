import json
import time

import pandas as pd
import requests
from bs4 import BeautifulSoup

# ---------- Configuration ----------

BASE_URL = "https://www.tayara.tn"        # Test de panne : "https://www.tayaraaaa.tn"
HEADERS = {"User-Agent": "Mozilla/5.0"}

FIRST_PAGE = 1
LAST_PAGE = 500                # Collecte complète : 500
SAVE_EVERY = 20                # Collecte complète : 20

MAX_RETRIES = 3
MAX_CONSECUTIVE_FAILURES = 5

OUTPUT_FILE = "data/raw/appartements.csv"


# ---------- Fonctions ----------

def get_hits(page_num):
    """Récupère les annonces d'une page.
    Renvoie une liste (vide s'il n'y a plus d'annonces) ou None en cas d'erreur."""
    url = f"{BASE_URL}/listing/c/immobilier/appartements/?page={page_num}"

    try:
        response = requests.get(url, headers=HEADERS, timeout=10)
    except requests.RequestException as e:
        print(f"  Erreur réseau (page {page_num}) : {e}")
        return None

    if response.status_code != 200:
        print(f"  Code {response.status_code} (page {page_num})")
        return None

    soup = BeautifulSoup(response.text, "html.parser")
    script = soup.find("script", id="__NEXT_DATA__")

    if script is None:
        print(f"  Pas de __NEXT_DATA__ (page {page_num})")
        return None

    data = json.loads(script.string)
    hits = data["props"]["pageProps"]["searchedListingsAction"]["newHits"]
    return hits


def get_hits_with_retry(page_num):
    """Appelle get_hits jusqu'à MAX_RETRIES fois, avec une attente croissante."""
    for attempt in range(1, MAX_RETRIES + 1):
        hits = get_hits(page_num)
        if hits is not None:
            return hits

        wait = attempt * 5
        print(f"  Nouvel essai dans {wait} s ({attempt}/{MAX_RETRIES})")
        time.sleep(wait)

    return None


def parse_hit(hit):
    """Transforme une annonce brute en dictionnaire avec les colonnes utiles."""
    return {
        "id": hit["id"],
        "title": hit["title"],
        "description": hit["description"],
        "price": hit["price"],
        "governorate": hit["location"]["governorate"],
        "delegation": hit["location"]["delegation"],
        "sub_category": hit["metadata"]["subCategory"],
        "published_on": hit["metadata"]["publishedOn"],
        "is_shop": hit["metadata"]["publisher"]["isShop"],
    }


def save_csv(hits):
    """Sauvegarde les annonces (sans doublons d'id) et renvoie leur nombre."""
    rows = [parse_hit(hit) for hit in hits]
    df = pd.DataFrame(rows)
    df = df.drop_duplicates(subset="id")
    df.to_csv(OUTPUT_FILE, index=False, encoding="utf-8-sig")
    return len(df)


# ---------- Programme principal ----------

all_hits = []
failed_pages = []
consecutive_failures = 0

for page in range(FIRST_PAGE, LAST_PAGE + 1):
    hits = get_hits_with_retry(page)

    if hits is None:
        print(f"Page {page} abandonnée")
        failed_pages.append(page)
        consecutive_failures += 1
        if consecutive_failures >= MAX_CONSECUTIVE_FAILURES:
            print(f"{MAX_CONSECUTIVE_FAILURES} échecs de suite : arrêt de la collecte")
            break
        continue

    consecutive_failures = 0

    if len(hits) == 0:
        print(f"Page {page} vide : fin de la collecte")
        break

    all_hits.extend(hits)
    print(f"Page {page} : {len(hits)} annonces (total : {len(all_hits)})")

    if page % SAVE_EVERY == 0:
        n = save_csv(all_hits)
        print(f"  💾 Sauvegarde intermédiaire : {n} annonces uniques")

    time.sleep(2)

print(f"Pages abandonnées : {failed_pages}")

if len(all_hits) == 0:
    print("Aucune annonce récupérée : rien à sauvegarder.")
else:
    n = save_csv(all_hits)
    print(f"✅ Terminé : {n} annonces uniques sauvegardées")