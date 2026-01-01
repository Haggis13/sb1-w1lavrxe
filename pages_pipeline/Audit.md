# Repository Audit - Nordstolz Pages Pipeline

## Dato: 2026-01-01

## Repository Status

### Eksisterende struktur
- **Type**: Fresh Vite/React/TypeScript StackBlitz template
- **Branch**: `claude/pages-pipeline-setup-dwZWh`
- **Commit**: `21180b4` (Initial commit)

### Relevante eksisterende filer
| Fil | Status |
|-----|--------|
| nordstolz-porto-ruleset-template.json | **IKKE FUNNET** - Må opprettes |
| PROMT - NORDSTOLZ-SUPREME-MASTER.md | **IKKE FUNNET** - Ikke nødvendig |
| nordstolz_ollama_generator.py | **IKKE FUNNET** - Ingen konflikt |
| Eksisterende WXR/XML templates | **IKKE FUNNET** - Må opprettes |
| Eksisterende Elementor JSON | **IKKE FUNNET** - Må opprettes |

### Konklusjon
Repoet er **blankt** - ingen eksisterende generatorer eller templates.
Full implementasjon kreves fra scratch.

## Plan for implementasjon

### Mappstruktur som opprettes
```
pages_pipeline/
├── Audit.md                    # Denne filen
├── __init__.py
├── pages_csv_loader.py         # CSV parsing og validering
├── validators.py               # Valideringslogikk
├── seo_gate.py                 # SEO scoring (0-100, pass>=90)
├── content_builder.py          # HTML generering
├── elementor_builder.py        # Elementor JSON (containers)
├── wxr_builder.py              # WordPress WXR XML
├── pipeline.py                 # Orkestrator
├── cli.py                      # Kommandolinje-interface
├── llm_client.py               # Ollama API klient
├── templates/
│   └── elementor_base.json     # Base Elementor template
├── config/
│   └── nordstolz-porto-ruleset.json  # Design tokens
tests/
├── __init__.py
├── test_csv_no_empty_cells.py
├── test_content_min_length.py
├── test_seo_gate_scoring.py
├── test_wxr_well_formed.py
├── test_elementor_json_valid.py
sample/
├── sample_pages.csv            # Eksempel CSV
output/                         # Generert output
RUN_GENERATE_PAGES.command      # macOS launcher
verify.sh                       # Test runner
requirements.txt                # Python dependencies
README_START_HERE_PAGES.md      # Dokumentasjon
```

## Design Decisions

### 1. Elementor JSON
- Bruker **flexbox containers** (ikke legacy sections)
- Mobile-first med responsive breakpoints
- Porto-kompatible CSS-klasser

### 2. WXR XML
- Standard WordPress eXtended RSS format
- Inkluderer `_elementor_data` som serialisert JSON
- Rank Math SEO meta fields

### 3. SEO Gate
- Score basert på 10 dimensjoner (10 poeng hver)
- Minimum 90 for å passere
- Detaljert rapport ved feil

### 4. LLM Integrasjon
- Ollama API på `http://127.0.0.1:11434`
- Fallback til manuell modus hvis utilgjengelig
- Maks 3 regenereringer per side
