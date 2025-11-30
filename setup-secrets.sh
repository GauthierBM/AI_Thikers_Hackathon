#!/bin/bash

# Secrets Setup Script for Hackathon Luma
# This script helps you configure your Hugging Face token and other secrets

echo "🔐 Setting up secrets for Hackathon Luma..."
echo ""

# Check if .env.secrets already exists
if [ -f ".env.secrets" ]; then
    echo "⚠️  .env.secrets already exists!"
    read -p "Do you want to overwrite it? (y/N): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        echo "❌ Setup cancelled."
        exit 1
    fi
fi

# Create .env.secrets file
echo "📝 Creating .env.secrets file..."
cat > .env.secrets << EOF
# SECRETS FILE - DO NOT COMMIT TO VERSION CONTROL
# This file contains sensitive information and should be kept private

# Hugging Face Token for Open-Genmoji
# Get your token from: https://huggingface.co/settings/tokens
# You need to accept the model license at: https://huggingface.co/black-forest-labs/FLUX.1-dev
HF_TOKEN=

# Optional: Database credentials (if you want to override defaults)
# POSTGRES_DB=django_db
# POSTGRES_USER=django_user
# POSTGRES_PASSWORD=django_password

# Optional: Django secret key (if you want to override default)
# DJANGO_SECRET_KEY=your-secret-key-here
EOF

echo "✅ .env.secrets file created!"
echo ""

# Instructions for getting Hugging Face token
echo "🔑 To get your Hugging Face token:"
echo "1. Go to https://huggingface.co/join (create account if needed)"
echo "2. Go to https://huggingface.co/black-forest-labs/FLUX.1-dev"
echo "3. Click 'Request access' and accept the license"
echo "4. Go to https://huggingface.co/settings/tokens"
echo "5. Click 'New token' and create a token with 'Read' permissions"
echo "6. Copy the token (it starts with 'hf_')"
echo ""

# Prompt for token
read -p "🔑 Enter your Hugging Face token (or press Enter to skip): " hf_token

if [ ! -z "$hf_token" ]; then
    # Update the .env.secrets file with the token
    sed -i "s/HF_TOKEN=/HF_TOKEN=$hf_token/" .env.secrets
    echo "✅ Hugging Face token saved to .env.secrets!"
else
    echo "⚠️  No token provided. You can add it later by editing .env.secrets"
fi

echo ""
echo "🔐 Secrets setup complete!"
echo ""
echo "📋 Next steps:"
echo "1. Make sure .env.secrets is in your .gitignore (it should be!)"
echo "2. Run: docker-compose up --build -d"
echo "3. Your emoji generation will work with the AI model!"
echo ""
echo "🚀 Ready to start generating custom emojis!"
