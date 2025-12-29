FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

ENV GRAPH_STORE_PATH=/app/data/graph.json
ENV PORT=8000

EXPOSE 8000

CMD ["python", "main.py"]
