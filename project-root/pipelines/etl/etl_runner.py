import os
from extract import extract_text_from_pdf
from transform import transform
from load import load
from dotenv import load_dotenv

load_dotenv()

PDF_FOLDER = os.getenv("PDF_FOLDER", "./pdfs")

def run_etl():
    pdf_files = [f for f in os.listdir(PDF_FOLDER) if f.endswith(".pdf")]
    print(f"Encontrados {len(pdf_files)} PDFs.\n")

    for pdf in pdf_files:
        print(f"Procesando: {pdf}")

        try:
            text = extract_text_from_pdf(f"{PDF_FOLDER}/{pdf}")
        except Exception as e:
            print(f"-> No se pudo leer el PDF: {e}\n")
            continue
        if not text:
            print("-> Sin texto (puede ser una imagen escaneada), se omite\n")
            continue

        transformed = transform(text)
        result = load(transformed)

        if result["duplicate"]:
            print(f"-> Ya estaba cargado, candidato ID {result['id']}\n")
        else:
            print(f"-> Candidato cargado con ID {result['id']}\n")

if __name__ == "__main__":
    run_etl()
