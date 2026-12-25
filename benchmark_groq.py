"""Compare la latence : Groq et un petit modèle local sur CPU (modèles différents).
Nécessite GROQ_API_KEY ; le modèle local est téléchargé au premier lancement."""
import time, statistics
from transformers import pipeline
from rag import Assistant

questions = ["Comment voir mon solde Woyofal ?", "Quel numéro appeler en cas de panne ?",
             "Combien coûte un abonnement monophasé ?"]
a = Assistant()
local = pipeline("text-generation", model="Qwen/Qwen2.5-0.5B-Instruct")
tg, tl = [], []
for q in questions:
    tg.append(a.repondre(q)[2])
    t0 = time.perf_counter()
    ctx = "\n".join(d.page_content for d in a.index.similarity_search(q, k=4))
    local([{"role": "user", "content": f"Réponds brièvement avec ce contexte :\n{ctx}\nQuestion : {q}"}],
          max_new_tokens=150, do_sample=False)
    tl.append(time.perf_counter() - t0)
g, l = statistics.median(tg), statistics.median(tl)
print(f"Médiane Groq : {g:.2f} s | local : {l:.2f} s | rapport : {l/g:.1f}")
