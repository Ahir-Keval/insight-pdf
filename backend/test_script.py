import fitz
try:
    from services.document_processor import extract_text_from_pdf
    print("Imported successfully")
except Exception as e:
    print(f"Error: {e}")
