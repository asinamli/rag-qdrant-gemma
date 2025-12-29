from qdrant_client import QdrantClient
from qdrant_client.models import VectorParams, Distance, PointStruct
from embedding_test import get_embeddings

COLLECTION_NAME = "mevzuat_rag"
client = QdrantClient(url="http://localhost:6333")

def recreate_collection():
    client.recreate_collection(
        collection_name=COLLECTION_NAME,
        vectors_config=VectorParams(
            size=1024,
            distance=Distance.COSINE
        )
    )

def upsert_to_qdrant():
    print(" Dosyalar okunuyor ve vektörleştiriliyor...")
    chunks, embeddings = get_embeddings()

    points = []
    for i, (chunk, emb) in enumerate(zip(chunks, embeddings)):
        points.append(
            PointStruct(
                id=i,
                vector=emb.tolist(),
                payload={
                    "text": chunk["text"],
                    "madde": chunk["madde"],
                    "source": chunk["source"]  
                }
            )
        )

    print(f" {len(points)} adet veri Qdrant'a yükleniyor...")
    client.upsert(
        collection_name=COLLECTION_NAME,
        points=points
    )

    print(" Qdrant'a başarıyla kaydedildi:", len(points))

if __name__ == "__main__":
    recreate_collection()
    upsert_to_qdrant()