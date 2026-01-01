# Nordstolz Pages Pipeline

> Produksjonsklar pipeline for generering av WordPress/Elementor-sider fra CSV.

## Hurtigstart (Dobbelklikk)

### macOS
1. Dobbelklikk på `RUN_GENERATE_PAGES.command`
2. Velg din CSV-fil når filvelgeren åpnes
3. Velg output-mappe (eller bruk standard)
4. Vent på fullføring - du får en macOS-notifikasjon når ferdig

### Manuell kjøring (Terminal)
```bash
# Opprett virtuelt miljø
python3 -m venv venv
source venv/bin/activate

# Installer avhengigheter
pip install -r requirements.txt

# Kjør pipeline
python -m pages_pipeline.cli generate --csv din_fil.csv --out output/
```

---

## CSV-skjema

CSV-filen må ha følgende kolonner. **Alle celler må være fylt ut** (ingen tomme celler tillatt).

| Kolonne | Beskrivelse | Eksempel |
|---------|-------------|----------|
| `slug` | URL-slug (små bokstaver, bindestrek) | `luksus-sengetoy` |
| `title` | Sidetittel (30-60 tegn, inkluder nøkkelord) | `Luksus Sengetøy - Premium Kvalitet \| Nordstolz` |
| `meta_description` | Meta-beskrivelse (120-160 tegn) | `Oppdag vårt eksklusive utvalg av luksus sengetøy...` |
| `focus_keyword` | Primært SEO-nøkkelord | `luksus sengetøy` |
| `secondary_keywords` | Sekundære nøkkelord (kommaseparert) | `premium sengetøy,egyptisk bomull` |
| `hero_headline` | Hovedoverskrift (H1) | `Opplev Ultimat Komfort` |
| `hero_subheadline` | Underoverskrift | `Transform din soveopplevelse` |
| `content_intro` | Introduksjonsavsnitt | `Velkommen til Nordstolz...` |
| `content_body` | Hovedinnhold (kan ha flere avsnitt) | `Vårt luksus sengetøy er...` |
| `trust_points` | Tillitsindikatorer (kommaseparert) | `Premium kvalitet,30 dagers retur` |
| `cta_text` | CTA-knappetekst | `Se Kolleksjonen` |
| `cta_url` | CTA-destinasjon (starter med `/` eller `http`) | `/produkter/sengetoy` |
| `internal_links` | Interne lenker (kommaseparert) | `/om-oss,/kontakt` |

### Eksempel CSV-rad

```csv
slug,title,meta_description,focus_keyword,secondary_keywords,hero_headline,hero_subheadline,content_intro,content_body,trust_points,cta_text,cta_url,internal_links
luksus-sengetoy,Luksus Sengetøy - Premium Kvalitet | Nordstolz,Oppdag vårt eksklusive utvalg av luksus sengetøy. Høyeste kvalitet bomull for den ultimate søvnopplevelsen.,luksus sengetøy,"premium sengetøy,egyptisk bomull",Opplev Ultimat Komfort,Transform din soveopplevelse,Velkommen til vår eksklusive kolleksjon.,Vårt luksus sengetøy er laget av de beste materialene.,"Premium kvalitet,30 dagers retur",Se Kolleksjonen,/produkter/sengetoy,"/om-oss,/kontakt"
```

---

## Output-struktur

For hver side genereres følgende filer:

```
output/
├── <slug>/
│   ├── <slug>.wxr.xml         # WordPress import-fil
│   ├── <slug>.elementor.json  # Elementor-data
│   ├── content.json           # Innholdsdata
│   └── gate.json              # SEO-vurdering
├── report.json                # Samlet rapport
└── error_report.json          # (hvis CSV-feil)
```

### WXR XML
- Standard WordPress eXtended RSS format
- Post type: `page`
- Inkluderer `_elementor_data` som postmeta
- Rank Math SEO-felter ferdig utfylt

### Elementor JSON
- Flexbox containers (moderne Elementor)
- 5 seksjoner: Hero, Trust, Content, Proof, CTA
- Mobile-first responsive design
- Porto-kompatible CSS-klasser

---

## SEO-gate

Hver side vurderes på 10 dimensjoner (10 poeng hver = 100 totalt):

| Dimensjon | Hva vurderes |
|-----------|--------------|
| Title Optimization | Nøkkelord i tittel, lengde 30-60 tegn |
| Meta Description | Nøkkelord i beskrivelse, 120-160 tegn |
| Focus Keyword Usage | I H1, intro, subheadings |
| Content Length | Minimum 2500 synlige tegn |
| Heading Structure | H1 > H2 > H3 hierarki |
| Internal Linking | Minst 2 interne lenker |
| Keyword Density | 0.5-2.5% tetthet |
| Readability | Korte setninger, avsnitt |
| CTA Presence | Synlig handlingsknapp |
| Mobile Structure | Responsiv layout |

**Pass-terskel: 90/100**

---

## Kommandolinje-opsjoner

```bash
python -m pages_pipeline.cli generate [OPTIONS]

Opsjoner:
  --csv, -c PATH        CSV-fil (påkrevd)
  --out, -o PATH        Output-mappe (standard: output)
  --model, -m NAME      Ollama-modell (standard: llama3.2)
  --max-regens, -r N    Maks regenereringer per side (standard: 3)
  --no-llm              Kjør uten LLM-forbedring
  --site-url URL        Nettsted-URL for WXR (standard: https://nordstolz.no)
  --ruleset PATH        Sti til design-ruleset JSON

Eksempler:
  # Grunnleggende kjøring
  python -m pages_pipeline.cli generate --csv pages.csv

  # Med tilpasset output
  python -m pages_pipeline.cli generate --csv pages.csv --out build/

  # Sjekk Ollama-tilgjengelighet
  python -m pages_pipeline.cli check
```

---

## Ollama-integrasjon (Valgfritt)

For automatisk innholdsforbedring, installer Ollama:

1. Last ned: https://ollama.ai
2. Start Ollama: `ollama serve`
3. Hent modell: `ollama pull llama3.2`
4. Kjør pipeline uten `--no-llm`

Pipeline fungerer også uten Ollama (manuell modus).

---

## Feilsøking

### "CSV file not found"
- Sjekk at filstien er korrekt
- Bruk absolutt sti hvis relativ ikke fungerer

### "Empty cell not allowed"
- Alle CSV-celler må være fylt ut
- Sjekk `error_report.json` for spesifikke kolonner

### "SEO gate failed"
- Sjekk `gate.json` i output-mappen
- Utvid innhold til minst 2500 tegn
- Inkluder nøkkelord i tittel og H1

### "Ollama not available"
- Start Ollama: `ollama serve`
- Eller kjør med `--no-llm`

### Import-problemer i WordPress
- Bruk WordPress Importer plugin
- Sjekk at Elementor Pro er aktivert
- Verifiser at alle postmeta-felter importeres

---

## Design Tokens (Ruleset)

Standard design tokens finnes i `pages_pipeline/config/nordstolz-porto-ruleset.json`:

```json
{
  "colors": {
    "primary": "#1a1a2e",
    "accent": "#e94560",
    "background": "#ffffff"
  },
  "typography": {
    "font_family_heading": "Playfair Display",
    "font_family_body": "Open Sans"
  }
}
```

Bruk egen ruleset med `--ruleset din_ruleset.json`.

---

## Testing

```bash
# Kjør alle tester
./verify.sh

# Kun pytest
pytest tests/ -v

# Med coverage
pytest tests/ --cov=pages_pipeline
```

---

## Mappestruktur

```
pages_pipeline/
├── __init__.py
├── pages_csv_loader.py   # CSV-parsing
├── validators.py         # Validering
├── seo_gate.py           # SEO-scoring
├── content_builder.py    # HTML-generering
├── elementor_builder.py  # Elementor JSON
├── wxr_builder.py        # WXR XML
├── pipeline.py           # Orkestrator
├── cli.py                # Kommandolinje
├── llm_client.py         # Ollama-klient
└── config/
    └── nordstolz-porto-ruleset.json

tests/
├── test_csv_no_empty_cells.py
├── test_content_min_length.py
├── test_seo_gate_scoring.py
├── test_wxr_well_formed.py
└── test_elementor_json_valid.py

sample/
└── sample_pages.csv

output/                   # Generert output
```

---

## Lisens

Nordstolz proprietær. Kun for intern bruk.
