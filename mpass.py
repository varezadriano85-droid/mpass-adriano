import streamlit as st
import random
import string
from datetime import datetime
import json
import os

# Fichier pour sauvegarder l'historique
FICHIER_HISTORIQUE = "historique_mots_de_passe.json"

def charger_historique():
    """Charge l'historique depuis le fichier JSON"""
    if os.path.exists(FICHIER_HISTORIQUE):
        try:
            with open(FICHIER_HISTORIQUE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return []
    return []

def sauvegarder_historique(historique):
    """Sauvegarde l'historique dans le fichier JSON"""
    with open(FICHIER_HISTORIQUE, 'w', encoding='utf-8') as f:
        json.dump(historique, f, ensure_ascii=False, indent=2)

def generer_mot_de_passe(longueur, majuscules, minuscules, chiffres, symboles):
    charset = ""
    mot_de_passe = ""
    
    maj = string.ascii_uppercase
    min = string.ascii_lowercase
    num = string.digits
    sym = "!@#$%^&*()_+-=[]{}|;:,.<>?"
    
    if minuscules:
        charset += min
    if majuscules:
        charset += maj
    if chiffres:
        charset += num
    if symboles:
        charset += sym
    
    if not charset:
        return None
    
    if majuscules:
        mot_de_passe += random.choice(maj)
    if minuscules:
        mot_de_passe += random.choice(min)
    if chiffres:
        mot_de_passe += random.choice(num)
    if symboles:
        mot_de_passe += random.choice(sym)
    
    while len(mot_de_passe) < longueur:
        mot_de_passe += random.choice(charset)
    
    mot_de_passe_liste = list(mot_de_passe)
    random.shuffle(mot_de_passe_liste)
    
    return ''.join(mot_de_passe_liste)


def verifier_force(mdp):
    if not mdp:
        return "Aucun", 0, "gray"
    
    longueur = len(mdp)
    force = 0
    
    if longueur >= 8:
        force += 1
    if longueur >= 12:
        force += 1
    if longueur >= 16:
        force += 1
    if longueur >= 20:
        force += 1
    
    a_maj = any(c.isupper() for c in mdp)
    a_min = any(c.islower() for c in mdp)
    a_chiffre = any(c.isdigit() for c in mdp)
    a_symbole = any(not c.isalnum() for c in mdp)
    
    if a_min:
        force += 1
    if a_maj:
        force += 1
    if a_chiffre:
        force += 1
    if a_symbole:
        force += 1
    
    if force <= 2:
        niveau = "Faible"
        couleur = "red"
    elif force <= 4:
        niveau = "Moyen"
        couleur = "orange"
    elif force <= 6:
        niveau = "Bon"
        couleur = "yellow"
    else:
        niveau = "Tres fort"
        couleur = "green"
    
    return niveau, force, couleur


# Initialiser l'historique dans session_state
if 'historique' not in st.session_state:
    st.session_state.historique = charger_historique()

# Interface Streamlit
st.set_page_config(page_title="Generateur de Mots de Passe", page_icon="🔐", layout="wide")

st.title("🔐 Generateur de Mots de Passe Securises")
st.markdown("---")

# Créer deux colonnes principales
col_principale, col_historique = st.columns([2, 1])

# Colonne principale - Génération
with col_principale:
    # Sidebar pour les paramètres
    with st.container():
        st.header("⚙️ Parametres")
        
        col1, col2 = st.columns(2)
        
        with col1:
            nombre_mdp = st.number_input(
                "Nombre de mots de passe",
                min_value=1,
                max_value=100,
                value=1
            )
        
        with col2:
            longueur = st.slider(
                "Longueur du mot de passe",
                min_value=4,
                max_value=32,
                value=12
            )
        
        st.subheader("Types de caracteres")
        col3, col4, col5, col6 = st.columns(4)
        
        with col3:
            majuscules = st.checkbox("Majuscules (A-Z)", value=True)
        with col4:
            minuscules = st.checkbox("Minuscules (a-z)", value=True)
        with col5:
            chiffres = st.checkbox("Chiffres (0-9)", value=True)
        with col6:
            symboles = st.checkbox("Symboles (!@#$%...)", value=True)

    # Bouton de génération
    if st.button("🎲 Generer", type="primary", use_container_width=True):
        if not (majuscules or minuscules or chiffres or symboles):
            st.error("❌ Vous devez selectionner au moins un type de caractere !")
        else:
            st.markdown("---")
            st.subheader(f"📋 Resultats ({nombre_mdp} mot(s) de passe)")
            
            for i in range(nombre_mdp):
                mdp = generer_mot_de_passe(longueur, majuscules, minuscules, chiffres, symboles)
                niveau, score, couleur = verifier_force(mdp)
                
                # Ajouter à l'historique
                st.session_state.historique.insert(0, {
                    'mot_de_passe': mdp,
                    'longueur': len(mdp),
                    'niveau': niveau,
                    'score': score,
                    'couleur': couleur,
                    'date': datetime.now().strftime("%d/%m/%Y %H:%M:%S")
                })
                
                col1, col2 = st.columns([3, 1])
                
                with col1:
                    st.code(mdp, language=None)
                
                with col2:
                    if couleur == "green":
                        st.success(niveau)
                    elif couleur == "yellow":
                        st.warning(niveau)
                    elif couleur == "orange":
                        st.info(niveau)
                    else:
                        st.error(niveau)
                
                st.caption(f"Longueur: {len(mdp)} caracteres | Score: {score}/8")
                
                if i < nombre_mdp - 1:
                    st.markdown("---")
            
            # Sauvegarder l'historique après génération
            sauvegarder_historique(st.session_state.historique)

    st.markdown("---")
    st.info("💡 Conseil: Utilisez des mots de passe longs avec differents types de caracteres pour plus de securite!")

# Colonne historique
with col_historique:
    st.header("📜 Historique")
    
    if len(st.session_state.historique) > 0:
        # Boutons d'action
        col_btn1, col_btn2 = st.columns(2)
        
        with col_btn1:
            if st.button("🗑️ Effacer tout", use_container_width=True):
                st.session_state.historique = []
                sauvegarder_historique([])
                st.rerun()
        
        with col_btn2:
            if st.button("💾 Exporter", use_container_width=True):
                # Créer un fichier texte avec tous les mots de passe
                contenu = "HISTORIQUE DES MOTS DE PASSE\n"
                contenu += "="*50 + "\n\n"
                for idx, entry in enumerate(st.session_state.historique):
                    contenu += f"#{idx + 1} - {entry['date']}\n"
                    contenu += f"Mot de passe: {entry['mot_de_passe']}\n"
                    contenu += f"Longueur: {entry['longueur']} | Force: {entry['niveau']} | Score: {entry['score']}/8\n"
                    contenu += "-"*50 + "\n\n"
                
                st.download_button(
                    label="📥 Telecharger",
                    data=contenu,
                    file_name=f"mots_de_passe_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                    mime="text/plain",
                    use_container_width=True
                )
        
        st.markdown("---")
        
        # Filtre pour limiter l'affichage
        nb_afficher = st.selectbox(
            "Nombre a afficher",
            [10, 25, 50, 100, "Tout"],
            index=0
        )
        
        historique_affiche = st.session_state.historique
        if nb_afficher != "Tout":
            historique_affiche = st.session_state.historique[:nb_afficher]
        
        # Afficher l'historique
        for idx, entry in enumerate(historique_affiche):
            with st.expander(f"#{idx + 1} - {entry['date']}", expanded=(idx == 0)):
                st.code(entry['mot_de_passe'], language=None)
                
                col_a, col_b = st.columns(2)
                with col_a:
                    st.metric("Longueur", f"{entry['longueur']}")
                with col_b:
                    st.metric("Score", f"{entry['score']}/8")
                
                if entry['couleur'] == "green":
                    st.success(f"Force: {entry['niveau']}")
                elif entry['couleur'] == "yellow":
                    st.warning(f"Force: {entry['niveau']}")
                elif entry['couleur'] == "orange":
                    st.info(f"Force: {entry['niveau']}")
                else:
                    st.error(f"Force: {entry['niveau']}")
                
                # Bouton pour supprimer individuellement
                if st.button(f"🗑️ Supprimer", key=f"delete_{idx}"):
                    st.session_state.historique.pop(idx)
                    sauvegarder_historique(st.session_state.historique)
                    st.rerun()
        
        st.markdown("---")
        st.caption(f"Total: {len(st.session_state.historique)} mot(s) de passe genere(s)")
    else:
        st.info("Aucun mot de passe genere pour le moment. Commencez par generer un mot de passe!")