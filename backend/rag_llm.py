import time
import ollama
from sentence_transformers import SentenceTransformer
from qdrant_client import QdrantClient

# --- AYARLAR ---
# BU MODEL BİLGİSAYARINI HİÇ YORMAZ (1.5 GB RAM Yeter)
MODEL_NAME = "gemma2:2b" 
# ben bu modeli sevmedim ya en iyisi gemmaydı ama llama3.2 mi neyse o da oalbilier bellek sorun çünkü 
COLLECTION_NAME = "mevzuat_rag"

# Global değişkenler
embed_model = None
client = None

def initialize_rag():
    """API açılırken modelleri yükler"""
    global embed_model, client
    
    if embed_model is not None and client is not None:
        return

    print("⏳ Embedding modeli yükleniyor...")
    embed_model = SentenceTransformer("Ytu-ce-cosmos/turkish-e5-large")
    
    print("⏳ Qdrant bağlantısı yapılıyor...")
    client = QdrantClient(url="http://localhost:6333")
    print(f"✅ RAG Sistemi Hazır! Model: {MODEL_NAME}")

def ask(question, top_k=3):
    if embed_model is None or client is None:
        initialize_rag()

    start_time = time.time()

    try:
        # 1. Embedding
        query_embedding = embed_model.encode(
            f"query: {question}",
            normalize_embeddings=True
        )

        # 2. Qdrant Araması
        hits = client.query_points(
            collection_name=COLLECTION_NAME,
            query=query_embedding.tolist(),
            limit=top_k
        ).points

        if not hits:
            return "Mevzuatta bu konuyla ilgili bilgi bulamadım.", [], 0

        # 3. Context Hazırlama
        context_parts = []
        sources = []
        
        for h in hits:
            src = h.payload.get("source", "Bilinmeyen")
            txt = h.payload.get("text", "")
            sources.append(src)
            context_parts.append(f"KAYNAK: {src}\nİÇERİK: {txt}")

        unique_sources = list(set(sources))
        context_text = "\n\n".join(context_parts)

        # 4. LLM Prompt Ayarları (SENİN İSTEDİĞİN METİN)
        system_instruction = """Sen Üniversite mevzuatları konusunda uzman, yardımsever ve samimi bir danışmansın. 
        
        KURALLARIN:
        1. Robot gibi değil, samimi ve anlaşılır konuş.
        2. "Maddede şöyle yazar" deme, "Süreç şöyle işliyor" de.
        3. Hukuki terimleri öğrencilerin anlayacağı dile çevir.
        4. Sadece aşağıdaki 'MEVZUAT BİLGİLERİ'ni kullan, uydurma yapma.
        5. Cevabı kısa bir özetle veya iyi dilekle bitir.
        6. Eksik cevap verme, öğrencinin işini tam gör.
        
        """

        messages = [
            {
                "role": "system",
                "content": system_instruction
            },
            {
                "role": "user",
                "content": f"MEVZUAT BİLGİLERİ:\n{context_text}\n\nSORU: {question}"
            }
        ]

        # Cevabı Üret
        response = ollama.chat(
            model=MODEL_NAME,
            messages=messages,
            options={"temperature": 0.3}
        )

        duration = time.time() - start_time
        return response["message"]["content"], unique_sources, duration

    except Exception as e:
        print(f"HATA OLUŞTU: {e}")
        return f"Sistem hatası: {str(e)}", [], 0

if __name__ == "__main__":
    initialize_rag()
    while True:
        q = input("Soru (Çıkış 'q'): ")
        if q == 'q': break
        print(ask(q)[0])