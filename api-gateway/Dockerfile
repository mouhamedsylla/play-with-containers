FROM python:3.11-alpine

LABEL maintainer="play-with-containers"
LABEL description="API Gateway for microservices architecture"
LABEL version="1.0.0"

WORKDIR /app

# Créer un utilisateur non-root pour la sécurité
RUN adduser -u 1000 -D appuser

# Installer les dépendances Python
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copier le code source
COPY --chown=appuser:appuser . .

# Basculer vers l'utilisateur non-root
USER appuser

# Variables d'environnement
ENV PYTHONUNBUFFERED=1 \
    PORT=3000

# Port exposé
EXPOSE 3000

# Commande de démarrage
CMD ["python", "run.py"]
