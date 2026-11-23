import requests

url = "https://www.tayara.tn"
headers = {"User-Agent": "Mozilla/5.0"}

response = requests.get(url, headers=headers, timeout=10)

print(response.status_code)
print(len(response.text))
print(response.text[:500])