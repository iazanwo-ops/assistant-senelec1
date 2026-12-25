import csv, os, time
import streamlit as st
from rag import Assistant

st.set_page_config(page_title="Assistant Senelec", page_icon="⚡", layout="centered")
ROBOT = """<svg class="robot" viewBox="0 0 120 130" width="110">
<line x1="60" y1="22" x2="60" y2="8" stroke="#fff" stroke-width="4"/><circle class="led" cx="60" cy="8" r="6" fill="#ffb300"/>
<rect x="22" y="22" width="76" height="56" rx="20" fill="#fff"/><rect x="32" y="34" width="56" height="30" rx="14" fill="#0b2a5b"/>
<circle class="oeil" cx="47" cy="49" r="6" fill="#4dd0e1"/><circle class="oeil" cx="73" cy="49" r="6" fill="#4dd0e1"/>
<rect x="34" y="84" width="52" height="40" rx="14" fill="#fff"/><path d="M63 90 L52 107 H60 L56 119 L70 101 H61 Z" fill="#ff8f00"/>
<rect x="14" y="88" width="14" height="28" rx="7" fill="#cfe3ff"/><rect class="bras" x="92" y="88" width="14" height="28" rx="7" fill="#cfe3ff"/></svg>"""

st.markdown("""<style>
.bandeau{display:flex;align-items:center;gap:22px;padding:22px 26px;border-radius:22px;margin-bottom:18px;
background:linear-gradient(120deg,#0b2a5b,#1565c0,#00838f,#0b2a5b);background-size:300% 300%;
animation:fond 10s ease infinite;box-shadow:0 10px 30px rgba(21,101,192,.35)}
.bandeau h1{color:#fff;font-size:1.7rem;margin:0;padding:0}
.bandeau p{color:#e3f2fd;margin:8px 0 0}
.robot{flex-shrink:0;animation:flotte 3s ease-in-out infinite}
.oeil{animation:cligne 4s infinite;transform-box:fill-box;transform-origin:center}
.led{animation:pulse 1.2s infinite}
.bras{transform-box:fill-box;transform-origin:top;animation:salut 2.5s ease-in-out infinite}
.stButton>button{border-radius:16px;border:2px solid #ff8f00;min-height:3.4rem;transition:.25s}
.stButton>button:hover{transform:translateY(-4px);background:#ff8f00;color:#fff;box-shadow:0 8px 18px rgba(255,143,0,.4)}
[data-testid="stChatMessage"]{animation:entree .5s ease;border-radius:16px}
@keyframes fond{0%,100%{background-position:0% 50%}50%{background-position:100% 50%}}
@keyframes flotte{50%{transform:translateY(-8px)}}
@keyframes cligne{0%,92%,100%{transform:scaleY(1)}96%{transform:scaleY(.1)}}
@keyframes pulse{50%{opacity:.25}}
@keyframes salut{0%,60%,100%{transform:rotate(0)}70%,90%{transform:rotate(-35deg)}80%{transform:rotate(-15deg)}}
@keyframes entree{from{opacity:0;transform:translateY(12px)}}
</style>""", unsafe_allow_html=True)
st.markdown('<div class="bandeau">' + ROBOT.replace("\n", "") +
    '<div><h1>Bonjour, je suis votre assistant Senelec ⚡</h1>'
    '<p>Woyofal, abonnement, pannes, réclamations : je vous réponds.</p></div></div>', unsafe_allow_html=True)

if not os.getenv("GROQ_API_KEY"):
    st.error("Définissez la variable GROQ_API_KEY puis relancez."); st.stop()

@st.cache_resource(show_spinner="Chargement de la base…")
def charger():
    return Assistant()

a = charger()

def mots(texte):
    for m in texte.split(" "):
        yield m + " "
        time.sleep(0.03)

h = st.session_state.setdefault("h", [])

with st.sidebar:
    if st.button("🗑️ Nouvelle conversation"):
        h.clear(); st.rerun()

choix = None
if not h:
    st.subheader("Questions fréquentes")
    idees = {"🔋 Recharger Woyofal": "Comment recharger mon compteur Woyofal ?",
             "📊 Voir mon solde": "Comment voir mon solde Woyofal ?",
             "📝 S'abonner": "Comment s'abonner et combien ça coûte ?",
             "🚨 Signaler une panne": "Que faire en cas de coupure ?"}
    cols = st.columns(2)
    for i, (titre, question) in enumerate(idees.items()):
        if cols[i % 2].button(titre, width="stretch"):
            choix = question

q = st.chat_input("Écrivez votre question ici") or choix
if q:
    avant = "\n".join(f"Q: {x['q']}\nR: {x['r']}" for x in h[-3:])
    try:
        with st.spinner("Recherche en cours…"):
            r, s, t = a.repondre(q, avant)
        h.append({"q": q, "r": r, "s": s, "t": t, "neuf": True})
        st.rerun()
    except Exception as e:
        st.error(f"Service momentanément indisponible. Réessayez dans un instant. ({type(e).__name__})")

for i, x in enumerate(h):
    st.chat_message("user", avatar="🙋").write(x["q"])
    with st.chat_message("assistant", avatar="🤖"):
        if x.pop("neuf", False):
            st.write_stream(mots(x["r"]))
        else:
            st.write(x["r"])
        st.caption(f"Réponse en {x['t']:.2f} s")
        with st.expander("Sources consultées"):
            for p in x["s"]:
                st.text(p)
        note = st.feedback("thumbs", key=f"f{i}")
        if note is not None and x.get("note") != note:
            x["note"] = note
            with open("feedback.csv", "a", newline="", encoding="utf-8") as f:
                csv.writer(f).writerow([x["q"], x["r"], note])
