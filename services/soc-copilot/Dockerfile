FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY soc_copilot /app/soc_copilot

RUN adduser --disabled-password --uid 10001 --gecos "" analyst \
    && mkdir -p /reports \
    && chown -R analyst:analyst /reports /app

USER analyst
EXPOSE 8082
CMD ["python", "-m", "soc_copilot.copilot"]
