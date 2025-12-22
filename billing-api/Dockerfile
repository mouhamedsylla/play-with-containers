FROM python:3.11-alpine

LABEL maintainer="play-with-containers"
LABEL description="Billing API - RabbitMQ Consumer Service"
LABEL version="1.0.0"

WORKDIR /app

# Créer un utilisateur non-root pour la sécurité
RUN adduser -u 1000 -D appuser

# Installer les dépendances Python
COPY requirement.txt .
RUN pip install --no-cache-dir -r requirement.txt

# Copier le code source
COPY --chown=appuser:appuser . .

# Basculer vers l'utilisateur non-root
USER appuser

# Variables d'environnement
ENV PYTHONUNBUFFERED=1

# Pas de port exposé (consumer RabbitMQ, pas de serveur HTTP)

# Healthcheck basé sur le processus Python
HEALTHCHECK --interval=30s --timeout=3s --start-period=40s --retries=3 \
    CMD pgrep -f "python run.py" || exit 1

# Commande de démarrage du consumer
CMD ["python", "run.py"]
