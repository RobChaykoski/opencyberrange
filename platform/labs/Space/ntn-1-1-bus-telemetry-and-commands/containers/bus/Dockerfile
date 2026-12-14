FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app
COPY bus_server.py /app/bus_server.py

EXPOSE 8080
# The bus answers its own telemetry endpoint, so a healthy container is one that
# serves data — not merely one whose process is alive.
HEALTHCHECK --interval=10s --timeout=3s --retries=6 \
  CMD python -c "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:8080/telemetry').status==200 else 1)"

CMD ["python", "/app/bus_server.py"]
