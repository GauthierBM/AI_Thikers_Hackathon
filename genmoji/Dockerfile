FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install system dependencies (separate layer - rarely changes)
RUN apt-get update && apt-get install -y \
    git \
    curl \
    wget \
    && rm -rf /var/lib/apt/lists/*

# Upgrade pip (separate layer - rarely changes)
RUN pip install --upgrade pip

# Copy requirements first (for better layer caching)
COPY requirements.txt /app/requirements.txt

# Install Python dependencies (cached layer - only rebuilds if requirements.txt changes)
RUN pip install -r requirements.txt

# Clone Open-Genmoji repository (separate layer - only rebuilds if repo changes)
RUN git clone https://github.com/EvanZhouDev/open-genmoji.git /app/open-genmoji

# Copy our non-interactive download script
COPY download_model.py /app/

# Download the flux-dev LoRA using our automated script (separate layer - only downloads once unless model changes)
# This happens during build time, making the image self-contained
ARG BUILD_HF_TOKEN
ENV BUILD_HF_TOKEN=${BUILD_HF_TOKEN}
RUN python /app/download_model.py

# Copy the server code (separate layer - only rebuilds if server code changes)
COPY genmoji_server.py /app/open-genmoji/

# Create directories for generated emojis (separate layer)
RUN mkdir -p /app/open-genmoji/generated

# Set working directory to open-genmoji for the server
WORKDIR /app/open-genmoji

# Expose port for the API
EXPOSE 8001

# Command to run the server
CMD ["python", "genmoji_server.py"]
