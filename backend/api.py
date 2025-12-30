"""
from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from contextlib import asynccontextmanager
import rag_llm 
import traceback # Hata takibi için

# --- LIFESPAN (BAŞLANGIÇ AYARLARI) ---
@asynccontextmanager
async def lifespan(app: FastAPI):
    print("\n🚀 API Başlatılıyor...")
    try:
        rag_llm.initialize_rag()
    except Exception as e:
        print(f"⚠️ Başlangıçta hata oluştu: {e}")
    yield
    print("🛑 API Kapatılıyor...")

app = FastAPI(lifespan=lifespan)

class Question(BaseModel):
    question: str

@app.post("/ask")
def ask_question(q: Question):
    try:
        # RAG fonksiyonunu çağır
        answer, sources, duration = rag_llm.ask(q.question)

        return {
            "answer": answer,
            "sources": sources,
            "duration": round(duration, 2)
        }
    
    except Exception as e:
        # HATA OLURSA BURASI ÇALIŞACAK
        hata_mesaji = str(e)
        traceback.print_exc() # Terminale detaylı hatayı basar
        
        # Tarayıcıya da hatayı göstersin diye 500 koduyla mesajı yolluyoruz
        return JSONResponse(
            status_code=500, 
            content={"detail": f"HATA OLUŞTU: {hata_mesaji}"}
        )

@app.get("/")
def read_root():
    return {"message": "RAG API Çalışıyor!"}"""


from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware # <-- 1. BU SATIR EKLENDİ
from pydantic import BaseModel
from contextlib import asynccontextmanager
import rag_llm 
import traceback 

# --- LIFESPAN (BAŞLANGIÇ AYARLARI) ---
@asynccontextmanager
async def lifespan(app: FastAPI):
    print("\n🚀 API Başlatılıyor...")
    try:
        rag_llm.initialize_rag()
    except Exception as e:
        print(f"⚠️ Başlangıçta hata oluştu: {e}")
    yield
    print("🛑 API Kapatılıyor...")

app = FastAPI(lifespan=lifespan)

# --- 2. CORS AYARLARI BURAYA EKLENDİ ---
# Bu ayar sayesinde tarayıcıdaki HTML dosyası, Python sunucusuyla konuşabilir.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # "*" demek her yerden gelen isteği kabul et demektir (Geliştirme için en rahatı)
    allow_credentials=True,
    allow_methods=["*"],  # GET, POST vb. hepsine izin ver
    allow_headers=["*"],
)
# ---------------------------------------

class Question(BaseModel):
    question: str

@app.post("/ask")
def ask_question(q: Question):
    try:
        # RAG fonksiyonunu çağır
        answer, sources, duration = rag_llm.ask(q.question)

        return {
            "answer": answer,
            "sources": sources,
            "duration": round(duration, 2)
        }
    
    except Exception as e:
        # HATA OLURSA BURASI ÇALIŞACAK
        hata_mesaji = str(e)
        traceback.print_exc() 
        
        return JSONResponse(
            status_code=500, 
            content={"detail": f"HATA OLUŞTU: {hata_mesaji}"}
        )

@app.get("/")
def read_root():
    return {"message": "RAG API Çalışıyor!"}