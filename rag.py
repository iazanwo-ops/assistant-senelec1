import os, re, time
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_groq import ChatGroq

EMB = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
LLM = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")

def nettoyer(t):
    t = t.replace("\u00a0", " ")
    t = re.sub(r"[^\w\s.,;:!?'’()%+@/#«»-]", "", t)
    return re.sub(r"[ \t]+", " ", t).strip()

def decouper(chemin="base_senelec.txt"):
    texte = nettoyer(open(chemin, encoding="utf-8").read())
    split = RecursiveCharacterTextSplitter(chunk_size=700, chunk_overlap=100)
    morceaux = []
    for sec in re.split(r"(?m)^## ", texte):
        if not sec.strip(): continue
        titre, _, corps = sec.partition("\n")
        morceaux += [f"{titre}\n{c}" for c in split.split_text(corps)]
    return morceaux

class Assistant:
    def __init__(self):
        emb = HuggingFaceEmbeddings(model_name=EMB, encode_kwargs={"normalize_embeddings": True})
        self.index = FAISS.from_texts(decouper(), emb)
        self.index.save_local("index_faiss")
        self.llm = ChatGroq(model=LLM, temperature=0, max_tokens=800, reasoning_effort="medium")

    def repondre(self, question, historique=""):
        t0 = time.perf_counter()
        docs = self.index.similarity_search(question, k=4)
        contexte = "\n\n".join(d.page_content for d in docs)
        systeme = ("Tu es l'assistant client de Senelec. Réponds en français, brièvement, "
            "uniquement avec le CONTEXTE. Si l'information n'y est pas, dis-le et renvoie au 33 867 66 66. "
            "Refuse poliment les sujets sans rapport avec Senelec. Si la question est ambiguë, "
            "demande une précision. Termine par la source.")
        msg = f"CONTEXTE:\n{contexte}\n\nHISTORIQUE:\n{historique}\n\nQUESTION: {question}"
        rep = self.llm.invoke([("system", systeme), ("human", msg)]).content
        return rep, [d.page_content for d in docs], time.perf_counter() - t0
