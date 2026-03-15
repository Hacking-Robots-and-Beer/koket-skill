---
name: koket
description: Sök recept och få matlagningstips från Köket.se (koket.se).
metadata: {"openclaw":{"emoji":"🍳","requires":{"bins":["python3"],"env":[]}}}
---

## What it does

Hämtar recept från Köket.se (https://www.koket.se) och returnerar:
- Sökresultat för en maträtt eller ingrediens
- Fullständigt recept med ingredienser och instruktioner
- Förslag på vad man kan laga (inom en viss kategori)

Ingen autentisering krävs. All data hämtas live från koket.se.

## Inputs

| Source | Name | Required | Description |
|--------|------|----------|-------------|
| arg | `--action` | yes | `search`, `recipe`, eller `suggest` |
| arg | `--query` | search: yes | Sökord, t.ex. "pasta carbonara" |
| arg | `--url` | recipe: yes | Full URL till receptet, t.ex. `https://www.koket.se/slug` |
| arg | `--category` | suggest: no | Kategori: `vegetariskt`, `kyckling`, `kött`, `fisk`, `pasta`, `snabb`, `dessert` – standard: slumpmässigt |

## Workflow

1. **Kör skriptet** — hitta skill-katalogen och kör:
   ```bash
   python3 "$SKILL_DIR/koket.py" --action {action} [--query Q] [--url U] [--category C]
   ```

2. **Parsa JSON-output** — skriptet skriver ett JSON-objekt till stdout:

   **search:**
   ```json
   {
     "results": [{"name": "...", "url": "...", "rating_count": 42}],
     "query": "pasta"
   }
   ```

   **recipe:**
   ```json
   {
     "name": "...",
     "author": "...",
     "yield": "4 portioner",
     "total_time": "30 min",
     "rating": "4.5/5",
     "ingredients": ["350g pasta", "..."],
     "instructions": ["Koka pastan...", "..."],
     "url": "..."
   }
   ```

   **suggest:**
   ```json
   {
     "suggestions": [{"name": "...", "url": "...", "rating_count": 10}],
     "category": "vegetariskt"
   }
   ```

   Om nyckeln `"error"` finns överst → behandla som fel (se Failure handling).

3. **Formatera svaret** — se Output format.

## Output format

### search
Visa en numrerad lista med matchande recept:

```
🔍 Sökresultat för "pasta" på Köket.se

1. Pasta carbonara — ⭐ 127 röster
   https://www.koket.se/pasta-carbonara
2. ...

Vill du ha fullständigt recept för något av dessa?
```

### recipe
Visa receptet strukturerat:

```
🍳 [Receptnamn]
👨‍🍳 [Chef/Källa]  |  ⏱ [tid]  |  🍽 [portioner]  |  ⭐ [betyg]

Ingredienser:
• ...
• ...

Gör så här:
1. ...
2. ...
```

### suggest
Visa 3–5 förslag och fråga vad användaren vill laga:

```
🍴 Förslag på vad du kan laga [inom kategori]:

1. [Namn] — ⭐ [röster]
   https://...
2. ...

Vilket av dessa vill du laga? Jag kan visa hela receptet!
```

## Guardrails

- **Read-only** — skriptet hämtar aldrig, skriver aldrig till koket.se.
- **No fabrication** — visa bara data som faktiskt returneras. Uppfinn inte ingredienser eller steg.
- **Single source of truth** — all data kommer direkt från skriptets JSON-output.

## Python dependencies

Kräver `requests` och `beautifulsoup4`. Bundlas i `local/`-katalogen precis som vklass-skill:

```
skills/koket/local/lib/python3/site-packages/
```

## Failure handling

| Scenario | Action |
|----------|--------|
| Nätverksfel / timeout | Visa `{"error": "..."}` från skriptet verbatim |
| Inga sökresultat | Visa: "Hittade inga recept för [query] på Köket.se." |
| Ogiltig recept-URL | Visa felmeddelandet; föreslå att söka i stället |
| `python3` saknas | Råd: "python3 krävs. Installera med din pakethanterare." |
| Saknade Python-deps | Skriptet rapporterar: "Run: pip install requests beautifulsoup4" |
