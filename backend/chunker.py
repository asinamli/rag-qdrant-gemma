import re

def normalize_text(text: str) -> str:
    text = text.replace("\n", " ")
    text = re.sub(r"-\s+", "", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()

def split_with_overlap(text, chunk_size=600, overlap=150):
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        start += chunk_size - overlap
    return chunks

def chunk_mevzuat(documents: list):
    """
    documents: [{'source': '...', 'text': '...'}, ...] formatında liste bekler.
    """
    all_chunks = []

    for doc in documents:
        raw_text = doc["text"]
        source_name = doc["source"]
        
        text = normalize_text(raw_text)
        pattern = r"(MADDE\s+\d+)"
        parts = re.split(pattern, text)

        current_madde = ""

        for part in parts:
            if re.match(pattern, part):
                current_madde = part.strip()
            else:
                if not part.strip():
                    continue

                if len(part) > 800:
                    sub_chunks = split_with_overlap(part)
                    for sub in sub_chunks:
                        all_chunks.append({
                            "source": source_name, 
                            "madde": current_madde,
                            "text": sub
                        })
                else:
                    all_chunks.append({
                        "source": source_name, 
                        "madde": current_madde,
                        "text": part
                    })

    return all_chunks