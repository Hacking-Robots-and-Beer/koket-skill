# koket-skill

OpenClaw skill för att söka recept och få matlagningstips från [Köket.se](https://www.koket.se).

---

## Vad den gör

- **Sök** recept efter maträtt eller ingrediens
- **Hämta** fullständigt recept med ingredienser och steg-för-steg-instruktioner
- **Förslag** på vad man kan laga inom en viss kategori

Ingen autentisering krävs. All data hämtas live från koket.se.

---

## Krav

- `python3`
- Inga miljövariabler krävs

Python-paket (`requests`, `beautifulsoup4`) bundlas i `skills/koket/local/`.

---

## Installation

Kopiera eller symlänka `skills/koket/` till din OpenClaw workspace:

```bash
cp -r skills/koket ~/.openclaw/skills/
# eller symlänk:
ln -s $(pwd)/skills/koket ~/.openclaw/skills/koket
```

---

## Användning

### I OpenClaw

```
/koket
```

### Direkt via CLI

```bash
# Sök recept
python3 skills/koket/koket.py --action search --query "tacos"

# Hämta fullständigt recept
python3 skills/koket/koket.py --action recipe --url "https://www.koket.se/louise-fish-tacos"

# Förslag inom kategori
python3 skills/koket/koket.py --action suggest --category kyckling
```

**Tillgängliga kategorier för `suggest`:** `vegetariskt`, `kyckling`, `kött`, `fisk`, `pasta`, `snabb`, `dessert`

---

## Output-exempel

### search
```json
{
  "query": "tacos",
  "results": [
    {"name": "Louise fish tacos", "url": "https://www.koket.se/louise-fish-tacos", "rating_count": 9},
    {"name": "Fish tacos med krispig kålsallad", "url": "...", "rating_count": 3}
  ]
}
```

### recipe
```json
{
  "name": "Louise fish tacos",
  "author": "Louise Johansson",
  "yield": "4 portioner",
  "total_time": "30 min",
  "rating": "4.5/5 (9 röster)",
  "ingredients": ["400g torskfilé", "..."],
  "instructions": ["Krydda fisken...", "..."],
  "url": "https://www.koket.se/louise-fish-tacos"
}
```

### suggest
```json
{
  "category": "kyckling",
  "suggestions": [
    {"name": "Helstekt kyckling med dragonsmör", "url": "...", "rating_count": 78}
  ]
}
```

---

## Kubernetes-deployment

Se `skills/koket/local/README.md` för instruktioner om hur paketen kopieras till OpenClaw-podden och hur PersistentVolume sätts upp.

---

## Filstruktur

```
skill-koket/
└── skills/
    └── koket/
        ├── SKILL.md                          # OpenClaw skill-definition
        ├── koket.py                          # Python CLI-skript
        └── local/
            ├── README.md
            └── lib/python3/site-packages/    # bundlade Python-paket
```
