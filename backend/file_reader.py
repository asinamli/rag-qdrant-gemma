from PyPDF2 import PdfReader
from docx import Document
import os

FILES_DIR = "files"

def read_pdf(path: str) -> str:
    reader = PdfReader(path)
    text = ""
    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            text += page_text + "\n"
    return text

def read_docx(path: str) -> str:
    doc = Document(path)
    return "\n".join([p.text for p in doc.paragraphs if p.text.strip()])

def read_all_documents():
    """
    Dosyaları okur ve her birini kaynak ismiyle beraber liste olarak döner.
    Dönüş formatı: [{'source': 'yonetmelik.pdf', 'text': '...'}, ...]
    """
    documents = []

    if not os.path.exists(FILES_DIR):
        print(f"UYARI: '{FILES_DIR}' klasörü bulunamadı.")
        return []

    for file in os.listdir(FILES_DIR):
        path = os.path.join(FILES_DIR, file)
        content = ""

        if file.endswith(".pdf"):
            content = read_pdf(path)
        elif file.endswith(".docx"):
            content = read_docx(path)
        
        if content:
            documents.append({
                "source": file,  
                "text": content
            })

    return documents