#!/bin/bash

# Build script for Genmoji with Hugging Face authentication
# This script builds the genmoji service with the model pre-downloaded

echo "🔨 Building Genmoji service with model download..."
echo ""

# Check if .env.secrets exists
if [ ! -f ".env.secrets" ]; then
    echo "❌ .env.secrets file not found!"
    echo "Please run ./setup-secrets.sh first to configure your Hugging Face token."
    exit 1
fi

# Source the secrets file
source .env.secrets

# Check if HF_TOKEN is set
if [ -z "$HF_TOKEN" ]; then
    echo "❌ HF_TOKEN not found in .env.secrets!"
    echo "Please add your Hugging Face token to .env.secrets:"
    echo "HF_TOKEN=hf_your_token_here"
    exit 1
fi

echo "🔐 Using Hugging Face token for build authentication..."
echo ""

# Build the genmoji service with the token
echo "🏗️  Building genmoji service (this may take 10-15 minutes)..."
echo ""

docker-compose build \
  --build-arg BUILD_HF_TOKEN="$HF_TOKEN" \
  genmoji

if [ $? -eq 0 ]; then
    echo ""
    echo "✅ Genmoji service built successfully!"
    echo ""
    echo "🎉 The model is now pre-downloaded in the Docker image."
    echo "🚀 Start the service with: docker-compose up -d genmoji"
    echo ""
    echo "📋 Benefits:"
    echo "  ✅ Faster startup (no download time)"
    echo "  ✅ Self-contained image"
    echo "  ✅ Works offline once built"
    echo "  ✅ No runtime authentication needed"
else
    echo ""
    echo "❌ Build failed!"
    echo "Please check the error messages above."
    exit 1
fi
