import base64
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from google import genai

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    sys.exit("Manca GEMINI_API_KEY: aggiungila al file .env")

client = genai.Client(api_key=api_key, http_options={"api_version": "v1beta"})

CARTELLA = Path("preventivi")

QUESTIONS = {
    "conviene": {
        "type": "score",
        "instructions": "Valuta quanto conviene accettare il preventivo.",
        "criteria": [
            "non conviene",
            "conviene poco",
            "conviene",
            "conviene molto",
        ],
    },
    "categoria": {
        "type": "choice",
        "instructions": "Classifica il preventivo in base al costo.",
        "criteria": {
            "economico": "Costo basso rispetto al mercato",
            "medio": "Costo in linea con il mercato",
            "alto": "Costo superiore al mercato",
        },
    },
    "categoria_qualita": {
        "type": "choice",
        "instructions": "Classifica la qualità del preventivo.",
        "criteria": {
            "bassa": "Qualità di materiali/servizi scarsa o poco dettagliata",
            "media": "Qualità nella norma",
            "alta": "Qualità elevata e ben documentata",
        },
    },
    "scelta": {
        "type": "choice",
        "instructions": "Scegli se accettare o rifiutare il preventivo.",
        "criteria": {
            "accettare": "Il preventivo conviene",
            "rifiutare": "Il preventivo non conviene",
        },
    },
}

files = sorted(CARTELLA.glob("*.pdf"), key=lambda p: p.stat().st_mtime, reverse=True)
if not files:
    sys.exit(f"Nessun PDF trovato nella cartella '{CARTELLA}'")

for file in files:
    print(f"\n=== {file.name} ===")
    pdf_b64 = base64.b64encode(file.read_bytes()).decode("utf-8")

    try:
        result = client.decisions.create(
            model="gemini-decision-2",
            input=[
                {
                    "type": "document",
                    "data": pdf_b64,
                    "mime_type": "application/pdf",
                },
            ],
            questions=QUESTIONS,
        )
    except Exception as e:
        print(f"Errore durante l'analisi: {e}")
        continue

    print(f"Punteggio di convenienza: {result.answers['conviene']}")
    print(f"Categoria di costo: {result.answers['categoria']}")
    print(f"Qualità: {result.answers['categoria_qualita']}")
    print(f"Scelta: {result.answers['scelta']}")
