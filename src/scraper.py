import json
import time

import pandas as pd
import requests
from bs4 import BeautifulSoup

HEADERS = {"User-Agent": "Mozilla/5.0"}


# ---------- Fonctions ----------

def get_hits(page_num):
    url = f"https://www.tayara.tn/listing/c/immobilier/?page={page_num}"

    response = requests.get(url, headers=HEADERS, timeout=10)
    soup = BeautifulSoup(response.text, "html.parser")
    script = soup.find("script", id="__NEXT_DATA__")

    if script is None:
        return []

    data = json.loads(script.string)
    hits = data["props"]["pageProps"]["searchedListingsAction"]["newHits"]
    return hits


def parse_hit(hit):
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


# ---------- Programme principal ----------

all_hits = []

for page in range(1, 4):
    hits = get_hits(page)
    all_hits.extend(hits)
    print(f"Page {page} : {len(hits)} annonces (total : {len(all_hits)})")
    time.sleep(2)

rows = [parse_hit(hit) for hit in all_hits]

df = pd.DataFrame(rows)
df.to_csv("data/raw/listings.csv", index=False, encoding="utf-8-sig")

print(f"{len(df)} annonces sauvegardées")