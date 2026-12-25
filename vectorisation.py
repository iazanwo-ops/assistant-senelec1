"""Construit et sauvegarde l'index FAISS à partir de base_senelec.txt."""
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from rag import EMB, decouper

morceaux = decouper()
emb = HuggingFaceEmbeddings(model_name=EMB, encode_kwargs={"normalize_embeddings": True})
FAISS.from_texts(morceaux, emb).save_local("index_faiss")
print(len(morceaux), "morceaux indexés")
