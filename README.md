# Assistant IA local avec Docker Compose

Assistant conversationnel qui tourne **entièrement en local**, sans clé API ni compte externe.
Projet réalisé dans le cadre d'un TP de 3e année de bachelor informatique (spécialisation IA) à l'ECE.

## Architecture

Deux conteneurs orchestrés par Docker Compose :

- **ollama** : serveur de modèles de langage, avec le modèle `llama3.2:1b`. Le modèle est stocké dans un volume Docker (`ollama-data`) pour ne pas être retéléchargé à chaque redémarrage.
- **web** : interface de chat en Python avec Streamlit, accessible depuis le navigateur. Elle communique avec Ollama par son nom de service (`http://ollama:11434`) sur le réseau interne de Compose.

Le port d'Ollama n'est volontairement pas exposé : seule l'interface web est accessible depuis la machine.

## Fonctionnalités

- Conversation avec historique : le modèle reçoit tout le contexte de l'échange
- Affichage de la réponse au fil de l'eau (streaming)
- Gestion des erreurs : message simple pour l'utilisateur, détails techniques et commande de résolution pour le développeur, erreurs écrites dans les logs du conteneur

## Lancer le projet

Prérequis : Docker avec Compose v2, environ 4 Go de RAM libres et 6 Go d'espace disque.

```bash
docker compose up -d --build
docker compose exec ollama ollama pull llama3.2:1b
```

Puis ouvrir **http://localhost:8501**.

## Structure

```
appli-ia/
├── docker-compose.yml
└── web/
    ├── Dockerfile
    └── app.py
```

## Technologies

Docker, Docker Compose, Ollama, Llama 3.2, Python, Streamlit

## Auteure

Jalila Ouedraogo