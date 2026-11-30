import json
import requests
from bs4 import BeautifulSoup

url = "https://www.tayara.tn/listing/c/immobilier/appartements/?page=1"
headers = {"User-Agent": "Mozilla/5.0"}
response = requests.get(url, headers=headers, timeout=10)
soup = BeautifulSoup(response.text, "html.parser")

script = soup.find("script", id="__NEXT_DATA__")

if script is None:
    print("Pas de __NEXT_DATA__ sur cette page")
else:
    data = json.loads(script.string)
    listings = data["props"]["pageProps"]["searchedListingsAction"]
    hits = listings["newHits"]
    print(listings["totalHitsCount"])

    print(json.dumps(hits[0], ensure_ascii=False, indent=2))

    with open("data/raw/sample_page.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print("JSON sauvegardé")