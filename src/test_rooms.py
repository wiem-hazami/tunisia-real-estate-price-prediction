from features import find_rooms

examples = [
    ("appartement s+2 haut standing", [2]),
    ("appartement s +2 haut standing", [2]),
    ("joli appartement s2", [2]),
    ("s1 meuble a cite les palmerais", [1]),
    ("un appartement s+0 meuble", [0]),
    ("beau studio a el ghazela", [0]),
    ("s plus 3 a nabeul", [3]),
    ("(s+2) cite latif 2 menzah 7", [2]),
    ("des appartements a vendre (s+1, s+2)", [1, 2]),
    ("appartement s+3/2/1 haut standing", [1, 2, 3]),
    ("appartement tranquille, bien situe", []),
    ("appartement s+2, 1er etage", [2]),
    ("s+2 avec 2 salles de bain", [2]),
    ("a louer un s plus trois meuble", [3]),
    ("appartement compose de deux chambres et un salon", [2]),
    ("3 chambres a coucher, salon", [3]),
    ("une chambre a coucher et un salon", [1]),
    ("s+2 avec 2 chambres", [2]),
    ("studio meuble s+1 khzema", [1]),
]

for text, expected in examples:
    result = find_rooms(text)
    status = "✅" if result == expected else "❌"
    print(f"{status} {text!r} → {result} (attendu : {expected})")