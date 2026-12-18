
FROM ots_ai_assistant-current-backend:latest

WORKDIR /app

# Install DeepEval only in the evaluation image
COPY evaluation/requirements.txt /app/evaluation/requirements.txt

RUN python -m pip install --no-cache-dir -r /app/evaluation/requirements.txt

CMD ["python", "--version"]
