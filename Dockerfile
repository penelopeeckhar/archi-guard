FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
RUN apt-get update && apt-get upgrade -y && rm -rf /var/lib/apt/lists/*
RUN useradd --create-home --uid 10001 archiguard
WORKDIR /app
COPY requirements-api.txt .
RUN pip install --no-cache-dir --upgrade pip && pip install --no-cache-dir -r requirements-api.txt \
    && pip uninstall -y pip  # inutile à l'exécution (et embarque une copie vulnérable de setuptools)
COPY archiguard ./archiguard
USER 10001
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=3s CMD python -c "import urllib.request;urllib.request.urlopen('http://127.0.0.1:8000/health')"
# Clés : ARCHIGUARD_API_KEYS (séparées par des virgules). Sans clé, l'API refuse toutes les requêtes.
CMD ["uvicorn", "archiguard.api:app_from_env", "--factory", "--host", "0.0.0.0", "--port", "8000"]
