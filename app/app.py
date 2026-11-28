"""Démo : détecteur de langue fɔ̀ngbè / français / anglais.

Projet d'apprentissage de Francis Dick ACCROMBESSY.
Modèle : Naive Bayes sur des groupes de 1 à 3 caractères (scikit-learn).
"""

import __main__
import os
import re
import unicodedata

import gradio as gr
import joblib


# 1. La fonction de nettoyage, identique à celle des notebooks.
#    Elle doit exister AVANT joblib.load : le modèle ne contient que son nom.
def normaliser(texte):
    """Minuscules + suppression de la ponctuation, sans toucher aux tons du fon."""
    texte = unicodedata.normalize("NFC", str(texte)).lower()
    texte = "".join(" " if unicodedata.category(c).startswith("P") else c for c in texte)
    return re.sub(r"\s+", " ", texte).strip()


# Le modèle a été sauvegardé dans Colab, où normaliser vivait dans "__main__".
# Cette ligne garantit que joblib la retrouve, quelle que soit
# la façon dont ce fichier est lancé.
__main__.normaliser = normaliser

# 2. Chargement du modèle (une seule fois, au démarrage).
modele = joblib.load("modele.joblib")

NOMS = {"fon": "Fon (fɔ̀ngbè)", "fr": "Français", "en": "Anglais"}

# Seuils tirés de l'analyse des erreurs (phase 5)
NB_MOTS_MIN = 3          # en dessous : texte trop court
CONFIANCE_MIN = 0.80     # en dessous : le modèle hésite


# 3. La fonction appelée à chaque phrase saisie.
def detecter(phrase):
    texte = normaliser(phrase)
    if not texte:
        return {}, "✍️ Écris une phrase pour lancer la détection."

    probas = modele.predict_proba([phrase])[0]
    resultat = {NOMS[langue]: float(p) for langue, p in zip(modele.classes_, probas)}

    avertissements = []
    if len(texte.split()) < NB_MOTS_MIN:
        avertissements.append(
            "⚠️ **Texte très court** : avec moins de 3 mots, le résultat est peu fiable."
        )
    if max(probas) < CONFIANCE_MIN:
        avertissements.append(
            "⚠️ **Le modèle hésite** entre plusieurs langues : résultat à prendre avec prudence."
        )
    return resultat, "\n\n".join(avertissements)


# 4. L'interface web.
demo = gr.Interface(
    fn=detecter,
    inputs=gr.Textbox(
        label="Ta phrase",
        placeholder="Exemple : a fɔ́n ganji à ?",
        lines=2,
    ),
    outputs=[
        gr.Label(label="Langue détectée", num_top_classes=3),
        gr.Markdown(),
    ],
    examples=[
        ["A fɔ́n ganji à ?"],
        ["a fon ganji a"],
        ["Je vais au marché ce matin."],
        ["The printer is not working."],
        ["Bonjour patron, a fɔn ganji à ?"],
        ["Ok"],
    ],
    title="Fon, français ou anglais ?",
    description=(
        "Tape une phrase : le modèle indique sa langue et son niveau de confiance. "
        "Le fon peut être écrit avec ou sans tons, comme sur WhatsApp."
    ),
    article=(
        "**Limites connues** : une seule langue est donnée pour toute la phrase "
        "(les mélanges fon-français sont souvent mal classés), les mots isolés et "
        "les noms propres (Bohicon, Abomey…) ne sont pas fiables, et toute autre "
        "langue sera classée fon, français ou anglais.  \n"
        "Projet d'apprentissage de Francis Dick ACCROMBESSY · Données : Zenodo "
        "(Fon-French Daily Dialogues, CC BY 4.0) et Tatoeba (CC BY 2.0 FR)."
    ),
    flagging_mode="never",
)

if __name__ == "__main__":
    # Sur Render, la variable PORT indique le port à utiliser (10000 par défaut).
    # Dans Colab, elle n'existe pas : Gradio choisit alors un port libre.
    port = os.environ.get("PORT")
    demo.launch(
        server_name="0.0.0.0",
        server_port=int(port) if port else None,
    )

