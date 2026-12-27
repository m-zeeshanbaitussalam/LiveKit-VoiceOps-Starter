FROM python:3.12-slim
WORKDIR /app
COPY pyproject.toml ./
COPY src ./src
COPY profiles ./profiles
RUN pip install --no-cache-dir ".[livekit]"
CMD ["python", "agent_worker.py", "start"]
