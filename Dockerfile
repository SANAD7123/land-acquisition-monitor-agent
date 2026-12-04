FROM python:3.12-slim

# Tesseract enables OCR for scanned PDFs and photos (English + Malayalam)
RUN apt-get update \
 && apt-get install -y --no-install-recommends tesseract-ocr tesseract-ocr-eng tesseract-ocr-mal \
 && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .

ENV PORT=10000 PYTHONUNBUFFERED=1
EXPOSE 10000
# One worker keeps a single monitoring loop; threads handle concurrent users.
CMD gunicorn wsgi:app --bind 0.0.0.0:${PORT} --workers 1 --threads 8 --timeout 120
