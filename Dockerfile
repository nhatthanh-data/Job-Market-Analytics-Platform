# 1. Base image
FROM python:3.11-slim-bookworm

# 2. Environment variables
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    TZ=Asia/Ho_Chi_Minh

# 3. Working directory
WORKDIR /app

# 4. Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    tzdata \
    libatomic1 \
    && ln -snf /usr/share/zoneinfo/$TZ /etc/localtime \
    && echo $TZ > /etc/timezone \
    && rm -rf /var/lib/apt/lists/*

# 5. Install Python dependencies
COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

# 6. Install Playwright Chromium and dependencies
RUN playwright install --with-deps chromium

# 7. Copy project source code
COPY main.py .
COPY src/ ./src/
COPY logs/ ./logs/

# 8. Create data directories
RUN mkdir -p /app/data/raw/careerviet \
    /app/data/raw/vietnamworks \
    /app/data/processed

# 9. Run ETL pipeline
CMD ["python", "main.py"]
