from features import find_surface

examples = [
    ("appartement 110 m2 haut standing", 110),
    ("superficie 85 m2", 85),
    ("surface : 120m2", 120),
    ("superficie net 50 m et avec espace commune 65 m", 50),
    ("appartement de 75,5 m2", 75.5),
    ("100 metres carres", 100),
    ("salon 30 m2, chambre 12 m2, total 105 m2", 105),
    ("a 50 m de la mer, appartement s+2", None),
    ("prix 1500 dt le m2", None),
    ("chambres 3/4 et 3,5/3,25", None),
    ("super emplacement a 10 min du centre", None),
    ("appartement s+2 meuble", None),
]

for text, expected in examples:
    result = find_surface(text)
    status = "✅" if result == expected else "❌"
    print(f"{status} {text!r} → {result} (attendu : {expected})")