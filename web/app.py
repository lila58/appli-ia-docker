import json
import os
import requests
import streamlit as st

OLLAMA = os.getenv("OLLAMA_URL", "http://ollama:11434")
MODEL = os.getenv("MODEL", "llama3.2:1b")


def lire_morceaux(reponse):
    for ligne in reponse.iter_lines():
        if ligne:
            morceau = json.loads(ligne)
            yield morceau.get("message", {}).get("content", "")


st.title("Mon assistant IA")

if "msgs" not in st.session_state:
    st.session_state.msgs = []

for m in st.session_state.msgs:
    st.chat_message(m["role"]).write(m["content"])

if prompt := st.chat_input("Posez votre question"):
    st.session_state.msgs.append({"role": "user", "content": prompt})
    st.chat_message("user").write(prompt)

    erreur = None
    try:
        with st.spinner("Réflexion..."):
            r = requests.post(
                f"{OLLAMA}/api/chat",
                json={"model": MODEL, "messages": st.session_state.msgs, "stream": True},
                stream=True,
                timeout=300,
            )
        if r.status_code != 200:
            erreur = r.json().get("error", f"code HTTP {r.status_code}")
    except requests.exceptions.ConnectionError:
        erreur = "connexion"
    except requests.exceptions.Timeout:
        erreur = "timeout"

    if erreur is None:
        with st.chat_message("assistant"):
            answer = st.write_stream(lire_morceaux(r))
        st.session_state.msgs.append({"role": "assistant", "content": answer})
    else:
        st.session_state.msgs.pop()
        if erreur == "connexion":
            message = "L'assistant est momentanément indisponible. Réessayez dans quelques instants."
            detail = f"Ollama est injoignable à l'adresse {OLLAMA}."
            action = "Pour redémarrer le conteneur Ollama, lancez :"
            commande = "docker compose start ollama"
        elif erreur == "timeout":
            message = "L'assistant met trop de temps à répondre. Réessayez dans quelques instants."
            detail = "Ollama n'a pas répondu dans le délai de 300 secondes."
            action = "Pour voir si un conteneur est surchargé (processeur, mémoire), lancez :"
            commande = "docker stats"
        elif "not found" in erreur:
            message = "L'assistant n'est pas encore prêt. Réessayez plus tard."
            detail = f"Le modèle {MODEL} n'est pas installé dans Ollama."
            action = "Pour télécharger le modèle dans le conteneur Ollama, lancez :"
            commande = f"docker compose exec ollama ollama pull {MODEL}"
        else:
            message = "Une erreur inattendue s'est produite. Réessayez dans quelques instants."
            detail = f"Erreur renvoyée par Ollama : {erreur}"
            action = "Pour lire le journal d'Ollama et comprendre l'erreur, lancez :"
            commande = "docker compose logs ollama"

        print(f"[ERREUR] {detail} {action} {commande}", flush=True)

        with st.chat_message("assistant"):
            st.error(message)
            with st.expander("Détails techniques"):
                st.write(detail)
                st.write(action)
                st.code(commande, language="bash")