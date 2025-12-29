import time
import ollama
from sentence_transformers import SentenceTransformer
from qdrant_client import QdrantClient

MODEL_NAME = "gemma2"  # Ollama modeli çok uzun sürüyor ama daha doğru cevaplar 

#MODEL_NAME = "llama3.2"  # Ollama modeli ile yapınca daha hızlı ama daha değişik cevaplar 

# bide ollama pull gemma2:2b dene 
#MODEL_NAME = "gemma2:2b"

print("Embedding modeli yükleniyor (Bekleyiniz)...")
embed_model = SentenceTransformer("Ytu-ce-cosmos/turkish-e5-large")

client = QdrantClient(url="http://localhost:6333")
COLLECTION_NAME = "mevzuat_rag"

def ask(question, top_k=3):
    start_time = time.time()
    
    print("Soru işleniyor...")
    query_embedding = embed_model.encode(
        f"query: {question}",
        normalize_embeddings=True
    )

    try:
        hits = client.query_points(
            collection_name=COLLECTION_NAME,
            query=query_embedding.tolist(),
            limit=top_k
        ).points
    except Exception as e:
        return f"Veritabanı Hatası: {e}", [], 0

    if not hits:
        return "Bilgi bulunamadı.", [], 0

    print(f" {len(hits)} adet bilgi bulundu.")

    context_parts = []
    sources = []
    
    for h in hits:
        source_name = h.payload.get('source', 'Bilinmeyen Kaynak') 
        text_content = h.payload['text']
        
        sources.append(source_name)
        context_parts.append(f"KAYNAK: {source_name}\nİÇERİK: {text_content}")

    unique_sources = list(set(sources))
    context_text = "\n\n".join(context_parts)

    messages = [
        {
            "role": "system",
            "content": """
            Sen Üniversite mevzuatları konusunda uzman, yardımsever ve samimi bir danışmansın. 
            Görevin: Sana verilen mevzuat maddelerini kullanarak kullanıcının sorusunu cevaplamak.
            
            DİKKAT ETMEN GEREKENLER:
            1. Robot gibi değil, bir insan gibi doğal, akıcı ve anlaşılır cümleler kur.
            2. "Maddede şöyle yazar..." demek yerine "Bunun için yapman gereken..." veya "Mevzuata göre süreç şöyle işliyor..." gibi konuşma dili kullan.
            3. Hukuki veya karmaşık terimleri, bir öğrencinin anlayacağı şekilde basitleştirerek anlat.
            4. Sadece sana verilen 'MEVZUAT BİLGİLERİ'ni temel al, dışarıdan bilgi uydurma.
            5. Cevabın sonunda, özetleyici veya yönlendirici kısa bir cümle ekle.
            6. Cevabında mutlaka kullanılan kaynakları listele.
            7. Soruya mevzuattaki bilgilerden eksik cevap verme tam doğru cevap ver.
            """
        },
        {
            "role": "user",
            "content": f"MEVZUAT BİLGİLERİ:\n{context_text}\n\nSORU: {question}"
        }
    ]

    print(" Danışman cevap hazırlıyor...")
    try:
        response = ollama.chat(
            model=MODEL_NAME, 
            messages=messages,
            options={'temperature': 0.3}
        )
        answer = response['message']['content']
        
        end_time = time.time()
        duration = end_time - start_time
        
        return answer, unique_sources, duration
        
    except Exception as e:
        return f"Ollama Hatası: {e}", [], 0


print("\n RAG SİSTEMİ BAŞLATILDI!")

while True:
    print("\n" + "="*50)
    soru = input("Soru sor (Çıkış için 'q'): ")
    
    if soru.lower() == 'q':
        print("Çıkış yapılıyor...")
        break
    
    cevap, kaynaklar, sure = ask(soru)
    
    print("\n DANIŞMAN CEVABI:\n")
    print(cevap)
    
    print("\n" + "-"*30)
    print(" KULLANILAN KAYNAKLAR:")
    if not kaynaklar:
        print("• Kaynak belirtilmedi.")
    else:
        for k in kaynaklar:
            print(f"• {k}")
        
    print(f"\n Cevaplama Süresi: {sure:.2f} saniye")



"""
import time
import ollama
from sentence_transformers import SentenceTransformer
from qdrant_client import QdrantClient

MODEL_NAME = "gemma2"

embed_model = SentenceTransformer("Ytu-ce-cosmos/turkish-e5-large")

client = QdrantClient(url="http://localhost:6333")
COLLECTION_NAME = "mevzuat_rag"

def ask(question, top_k=3):
    start_time = time.time()

    query_embedding = embed_model.encode(
        f"query: {question}",
        normalize_embeddings=True
    )

    hits = client.query_points(
        collection_name=COLLECTION_NAME,
        query=query_embedding.tolist(),
        limit=top_k
    ).points

    if not hits:
        return "Bilgi bulunamadı.", [], 0

    context_text = "\n\n".join(
        [f"{h.payload['text']}" for h in hits]
    )

    messages = [
        {
            "role": "system",
            "content": "Sen üniversite mevzuatı danışmanısın."
        },
        {
            "role": "user",
            "content": f"MEVZUAT:\n{context_text}\n\nSORU: {question}"
        }
    ]

    response = ollama.chat(
        model=MODEL_NAME,
        messages=messages,
        options={"temperature": 0.3}
    )

    duration = time.time() - start_time
    return response["message"]["content"], [], duration


#  SADECE TERMINALDEN ÇALIŞTIRILIRSA
if __name__ == "__main__":
    while True:
        q = input("Soru: ")
        if q == "q":
            break
        print(ask(q)[0])
"""