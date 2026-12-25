from fastapi import FastAPI
from pydantic import BaseModel
from rag import Assistant

app = FastAPI(title="API Assistant Senelec")
a = Assistant()

class Demande(BaseModel):
    question: str

@app.post("/ask")
def ask(d: Demande):
    r, s, t = a.repondre(d.question)
    return {"reponse": r, "sources": s, "temps_s": round(t, 2)}
