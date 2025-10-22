FROM python:3.10-slim

# Cài đặt dependencies system
RUN apt-get update && apt-get install -y \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copy requirements và cài đặt dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Copy source code
COPY . .

# Expose port
EXPOSE 3000

# Command để chạy app
CMD ["python", "run_api.py", "--host", "0.0.0.0", "--port", "3000", "--no-reload"]