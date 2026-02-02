import streamlit as st
import random
import string
import json
import hashlib
import os
from datetime import datetime

from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors

# ================= CONFIG =================
HIST_FILE = "historique.json"
PWD_FILE = "historique_pwd.hash"
PWD_PAR_DEFAUT = "ChangeMoi123!"

st.set_page_config(page_title="🔐 Générateur de mots de passe", layout="centered")

# ================= SÉCURITÉ =================
def hash_pwd(pwd):
    return hashlib.sha256(pwd.encode()).hexdigest()

def sauvegarder_hash(h):
    with open(PWD_FILE, "w", encoding="utf-8") as f:
        f.write(h)

def verifier_pwd(pwd):
    if not os.path.exists(PWD_FILE):
        sauvegarder_hash(hash_pwd(PWD_PAR_DEFAUT))
    with open(PWD_FILE, "r", encoding="utf-8") as f:
        return hash_pwd(pwd) == f.read()

# ================= HISTORIQUE =================
def charger_historique():
    if os.path.exists(HIST_FILE):
        with open(HIST_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

def sauvegarder_historique(h):
    with open(HIST_FILE, "w", encoding="utf-8") as f:
        json.dump(h, f, indent=2, ensure_ascii=False)

# ================= SCORE =================
def score_mdp(mdp):
    score = 0
    if len(mdp) >= 8: score += 1
    if len(mdp) >= 12: score += 1
    if any(c.islower() for c in mdp): score += 1
    if any(c.isupper() for c in mdp): score += 1
    if any(c.isdigit() for c in mdp): score += 1
    if any(not c.isalnum() for c in mdp): score += 1

    if score <= 2:
        return "Faible 🔴"
    elif score <= 4:
        return "Moyen 🟠"
    else:
        return "Fort 🟢"

# ================= GÉNÉRATION =================
def generer_mdp(longueur, maj, min, num, sym):
    charset = ""
    mdp = []

    if min:
        charset += string.ascii_lowercase
        mdp.append(random.choice(string.ascii_lowercase))
    if maj:
        charset += string.ascii_uppercase
        mdp.append(random.choice(string.ascii_uppercase))
    if num:
        charset += string.digits
        mdp.append(random.choice(string.digits))
    if sym:
        charset += "!@#$%&*"

    if not charset:
        return None

    while len(mdp) < longueur:
        mdp.append(random.choice(charset))

    random.shuffle(mdp)
    return "".join(mdp)

# ================= PDF =================
def exporter_pdf(historique):
    path = "historique_mots_de_passe.pdf"
    doc = SimpleDocTemplate(path, pagesize=A4)
    styles = getSampleStyleSheet()
    elements = []

    elements.append(Paragraph("Historique des mots de passe", styles["Title"]))
    elements.append(Spacer(1, 20))

    data = [["Date", "Mot de passe", "Longueur", "Score"]]
    for h in historique:
        data.append([
            h.get("date", "N/A"),
            h.get("mot", "N/A"),
            h.get("longueur", "N/A"),
            h.get("score", "N/A")
        ])

    table = Table(data, colWidths=[110, 200, 70, 90])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), colors.grey),
        ("TEXTCOLOR", (0,0), (-1,0), colors.whitesmoke),
        ("GRID", (0,0), (-1,-1), 1, colors.black),
        ("ALIGN", (2,1), (-1,-1), "CENTER")
    ]))

    elements.append(table)
    doc.build(elements)
    return path

# ================= SESSION =================
if "historique" not in st.session_state:
    st.session_state.historique = charger_historique()

if "unlock" not in st.session_state:
    st.session_state.unlock = False

# --- Migration ancien historique ---
for h in st.session_state.historique:
    if "score" not in h:
        h["score"] = score_mdp(h["mot"])
    if "longueur" not in h:
        h["longueur"] = len(h["mot"])

sauvegarder_historique(st.session_state.historique)

# ================= UI =================
st.title("🔐 Générateur de mots de passe sécurisés")

tab1, tab2 = st.tabs(["🔑 Générateur", "📜 Historique"])

# ================= TAB 1 =================
with tab1:
    st.subheader("Génération")

    nb = st.number_input(
        "Nombre de mots de passe",
        min_value=1,
        max_value=100,
        value=1
    )

    longueur = st.slider("Longueur", 8, 32, 12)

    st.markdown("### Types de caractères")
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        maj = st.checkbox("Majuscules", True)
    with col2:
        min_ = st.checkbox("Minuscules", True)
    with col3:
        num = st.checkbox("Chiffres", True)
    with col4:
        sym = st.checkbox("Symboles", True)

    if st.button("🎲 Générer"):
        if not any([maj, min_, num, sym]):
            st.error("Sélectionne au moins un type de caractère")
        else:
            for _ in range(nb):
                mdp = generer_mdp(longueur, maj, min_, num, sym)
                sc = score_mdp(mdp)

                st.code(mdp)
                st.write(f"📏 Longueur : **{len(mdp)}** | 🧠 Score : **{sc}**")

                st.session_state.historique.insert(0, {
                    "mot": mdp,
                    "date": datetime.now().strftime("%d/%m/%Y %H:%M"),
                    "longueur": len(mdp),
                    "score": sc
                })

            sauvegarder_historique(st.session_state.historique)

# ================= TAB 2 =================
with tab2:
    st.subheader("🔐 Accès à l’historique")

    with st.expander("🔁 Changer le mot de passe de l’historique"):
        ancien = st.text_input("Ancien mot de passe", type="password")
        nouveau = st.text_input("Nouveau mot de passe", type="password")
        confirmation = st.text_input("Confirmer le nouveau mot de passe", type="password")

        if st.button("Mettre à jour"):
            if not ancien or not nouveau or not confirmation:
                st.error("Tous les champs sont obligatoires")
            elif not verifier_pwd(ancien):
                st.error("Ancien mot de passe incorrect")
            elif nouveau != confirmation:
                st.error("Les mots de passe ne correspondent pas")
            elif len(nouveau) < 8:
                st.error("Mot de passe trop court (min 8)")
            else:
                sauvegarder_hash(hash_pwd(nouveau))
                st.session_state.unlock = False
                st.success("Mot de passe modifié. Reconnectez-vous.")

    st.markdown("---")

    if not st.session_state.unlock:
        pwd = st.text_input("Mot de passe de l’historique", type="password")
        if st.button("🔓 Déverrouiller"):
            if verifier_pwd(pwd):
                st.session_state.unlock = True
                st.rerun()
            else:
                st.error("Mot de passe incorrect")
    else:
        if st.button("📄 Exporter l’historique en PDF"):
            path = exporter_pdf(st.session_state.historique)
            with open(path, "rb") as f:
                st.download_button("⬇ Télécharger le PDF", f, "historique_mots_de_passe.pdf")

        st.markdown("---")

        for i, h in enumerate(st.session_state.historique):
            col1, col2 = st.columns([4, 1])
            with col1:
                st.code(h["mot"])
                st.write(
                    f"📏 {h['longueur']} | 🧠 {h['score']} | 🕒 {h['date']}"
                )
            with col2:
                if st.button("🗑️", key=f"del_{i}"):
                    st.session_state.historique.pop(i)
                    sauvegarder_historique(st.session_state.historique)
                    st.rerun()
