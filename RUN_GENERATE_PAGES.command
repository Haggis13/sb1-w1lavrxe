#!/bin/bash
#
# Nordstolz Pages Pipeline - macOS Launcher
# =========================================
# Dobbelklikk denne filen for å starte sidegenerering.
#
# Funksjoner:
# - Sjekker Python 3
# - Oppretter virtuelt miljø hvis nødvendig
# - Installerer avhengigheter
# - Åpner filvelger for CSV
# - Kjører pipeline
# - Viser macOS-notifikasjon når ferdig
#

set -e

# Finn script-mappen
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

echo "=========================================="
echo "  NORDSTOLZ PAGES PIPELINE"
echo "=========================================="
echo ""

# Sjekk Python 3
check_python() {
    if command -v python3 &> /dev/null; then
        PYTHON_CMD="python3"
    elif command -v python &> /dev/null; then
        PYTHON_VERSION=$(python --version 2>&1 | grep -oE '[0-9]+\.[0-9]+')
        if [[ "$PYTHON_VERSION" == 3.* ]]; then
            PYTHON_CMD="python"
        else
            echo "FEIL: Python 3 kreves men ikke funnet."
            echo "Installer Python 3 fra: https://www.python.org/downloads/"
            exit 1
        fi
    else
        echo "FEIL: Python ikke funnet."
        echo "Installer Python 3 fra: https://www.python.org/downloads/"
        exit 1
    fi
    echo "Python funnet: $($PYTHON_CMD --version)"
}

# Opprett virtuelt miljø
setup_venv() {
    if [ ! -d "venv" ]; then
        echo "Oppretter virtuelt miljø..."
        $PYTHON_CMD -m venv venv
    fi

    echo "Aktiverer virtuelt miljø..."
    source venv/bin/activate

    # Installer/oppdater avhengigheter
    if [ -f "requirements.txt" ]; then
        echo "Installerer avhengigheter..."
        pip install -q --upgrade pip
        pip install -q -r requirements.txt
    fi
}

# Åpne filvelger for CSV
select_csv_file() {
    echo "Åpner filvelger..."
    CSV_FILE=$(osascript -e '
        set theFile to choose file with prompt "Velg pages CSV-fil:" of type {"csv", "CSV", "public.comma-separated-values-text"}
        POSIX path of theFile
    ' 2>/dev/null)

    if [ -z "$CSV_FILE" ]; then
        echo "Ingen fil valgt. Avbryter."
        exit 0
    fi

    echo "Valgt fil: $CSV_FILE"
}

# Velg output-mappe
select_output_dir() {
    OUTPUT_DIR=$(osascript -e '
        set theFolder to choose folder with prompt "Velg output-mappe:"
        POSIX path of theFolder
    ' 2>/dev/null)

    if [ -z "$OUTPUT_DIR" ]; then
        OUTPUT_DIR="$SCRIPT_DIR/output"
        echo "Bruker standard output-mappe: $OUTPUT_DIR"
    else
        echo "Output-mappe: $OUTPUT_DIR"
    fi
}

# Kjør pipeline
run_pipeline() {
    echo ""
    echo "Starter sidegenerering..."
    echo "=========================================="
    echo ""

    # Kjør med --no-llm hvis Ollama ikke er tilgjengelig
    $PYTHON_CMD -m pages_pipeline.cli generate \
        --csv "$CSV_FILE" \
        --out "$OUTPUT_DIR" \
        --no-llm

    RESULT=$?
    return $RESULT
}

# Vis macOS-notifikasjon
show_notification() {
    local title="$1"
    local message="$2"
    local sound="$3"

    osascript -e "display notification \"$message\" with title \"$title\" sound name \"$sound\"" 2>/dev/null || true
}

# Hovedprogram
main() {
    check_python
    setup_venv
    select_csv_file
    select_output_dir

    START_TIME=$(date +%s)

    if run_pipeline; then
        END_TIME=$(date +%s)
        DURATION=$((END_TIME - START_TIME))

        echo ""
        echo "=========================================="
        echo "  FERDIG!"
        echo "=========================================="
        echo "Varighet: ${DURATION}s"
        echo "Output: $OUTPUT_DIR"
        echo ""

        show_notification "Nordstolz Pipeline" "Sidegenerering fullført!" "Glass"

        # Åpne output-mappen
        open "$OUTPUT_DIR"
    else
        echo ""
        echo "=========================================="
        echo "  FEIL UNDER GENERERING"
        echo "=========================================="
        echo "Sjekk error_report.json for detaljer."
        echo ""

        show_notification "Nordstolz Pipeline" "Feil under generering. Sjekk logg." "Basso"

        # Åpne output-mappen uansett
        if [ -d "$OUTPUT_DIR" ]; then
            open "$OUTPUT_DIR"
        fi
    fi

    echo "Trykk Enter for å lukke..."
    read -r
}

main
