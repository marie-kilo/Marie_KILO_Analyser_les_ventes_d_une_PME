# On part d'une image Python déjà prête (comme un PC avec Python installé)
FROM python:3.11-slim

# On définit le dossier de travail dans le conteneur
WORKDIR /app

# On installe la librairie "requests" (pour faire des requêtes HTTP)
RUN pip install --no-cache-dir requests

# On copie nos scripts et nos données dans le conteneur
COPY scripts/ ./scripts/
COPY data/ ./data/

# La commande qui se lance quand le conteneur démarre
CMD ["python", "scripts/main.py"]