FROM python:3.11-slim

RUN apt-get update && apt-get install -y openssl

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app/ .

RUN mkdir -p uploads

ENV PKI_SIGNING_KEY=key1

EXPOSE 9000

CMD ["python", "app.py"]