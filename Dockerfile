# Use a lightweight Python base image for production.
FROM python:3.12-slim

# Prevent Python from writing .pyc files and buffer stdout/stderr.
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Set the working directory inside the container.
WORKDIR /app

# Install system dependencies required by project packages.
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Copy dependency manifest first to leverage Docker cache.
COPY requirements.txt ./

# Install Python dependencies.
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Copy the full project into the container.
COPY . /app

# Expose FastAPI and Streamlit ports.
EXPOSE 8000
EXPOSE 8501

# Use startup.sh to launch both backend and frontend.
CMD ["bash", "startup.sh"]
