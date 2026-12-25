# Assistant client Senelec (RAG)

## Nécessaire
- Python 3.11 (certaines bibliothèques récentes n'acceptent plus 3.9)
- Clé API Groq (console.groq.com), connexion Internet
- Les fichiers de ce dossier

## Installation
    python -m venv venv
    venv\Scripts\activate        (Mac/Linux : source venv/bin/activate)
    pip install -r requirements.txt
    jupyter notebook assistant_senelec.ipynb

## Streamlit (dans un terminal, après avoir exécuté le notebook)
    set GROQ_API_KEY=votre_cle   (PowerShell : $env:GROQ_API_KEY="votre_cle" ; Mac/Linux : export GROQ_API_KEY=votre_cle)
    streamlit run app.py
Ouvrir http://localhost:8501. Arrêt : Ctrl+C.

## API (facultatif)
    uvicorn api:app --reload     puis http://localhost:8000/docs

## Choix techniques
- Embeddings multilingues MiniLM : légers, adaptés au français, exécutables sur CPU.
- FAISS : index local, sans serveur.
- LangChain : découpage, index et appel du modèle.
- Groq : accélère la génération par le LLM (pas les embeddings ni la recherche).
- Modèle openai/gpt-oss-20b, remplaçable par la variable GROQ_MODEL.

## Réglages
Taille des morceaux (700), recouvrement (100), k (4), température (0).

## Limites et déploiement
Base à enrichir (tarifs, agences, factures). Ne pas publier la clé API. Pour Streamlit Community Cloud : pousser sur GitHub avec rag.py et ajouter GROQ_API_KEY dans les Secrets.
