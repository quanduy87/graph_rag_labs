# Base image
FROM python:3.10-slim

# Set environment variables for Python and UTF-8 encoding
ENV PYTHONUNBUFFERED=1 \
    LANG=C.UTF-8 \
    LC_ALL=C.UTF-8 \
    PYTHONIOENCODING=utf-8

# Set working directory
WORKDIR /app

# Upgrade pip first to prevent wheel download issues
RUN pip install --no-cache-dir --upgrade pip

# Copy requirements and install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir --default-timeout=100 -r requirements.txt

# Copy all application source code
COPY . .

# Expose Streamlit port
EXPOSE 8501

# Command to launch Streamlit application
CMD ["python", "-m", "streamlit", "run", "app.py", "--server.address=0.0.0.0", "--server.port=8501"]
