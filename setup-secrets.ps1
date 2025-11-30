# Secrets Setup Script for Hackathon Luma (PowerShell)
# This script helps you configure your Hugging Face token and other secrets

Write-Host "🔐 Setting up secrets for Hackathon Luma..." -ForegroundColor Green
Write-Host ""

# Check if .env.secrets already exists
if (Test-Path ".env.secrets") {
    Write-Host "⚠️  .env.secrets already exists!" -ForegroundColor Yellow
    $response = Read-Host "Do you want to overwrite it? (y/N)"
    if ($response -notmatch '^[Yy]$') {
        Write-Host "❌ Setup cancelled." -ForegroundColor Red
        exit 1
    }
}

# Create .env.secrets file
Write-Host "📝 Creating .env.secrets file..." -ForegroundColor Blue
$secretsContent = @"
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
"@

Set-Content -Path ".env.secrets" -Value $secretsContent -NoNewline
Write-Host "✅ .env.secrets file created!" -ForegroundColor Green
Write-Host ""

# Instructions for getting Hugging Face token
Write-Host "🔑 To get your Hugging Face token:" -ForegroundColor Cyan
Write-Host "1. Go to https://huggingface.co/join (create account if needed)"
Write-Host "2. Go to https://huggingface.co/black-forest-labs/FLUX.1-dev"
Write-Host "3. Click 'Request access' and accept the license"
Write-Host "4. Go to https://huggingface.co/settings/tokens"
Write-Host "5. Click 'New token' and create a token with 'Read' permissions"
Write-Host "6. Copy the token (it starts with 'hf_')"
Write-Host ""

# Prompt for token
$hfToken = Read-Host "🔑 Enter your Hugging Face token (or press Enter to skip)"

if ($hfToken) {
    # Update the .env.secrets file with the token
    (Get-Content ".env.secrets") -replace 'HF_TOKEN=', "HF_TOKEN=$hfToken" | Set-Content ".env.secrets"
    Write-Host "✅ Hugging Face token saved to .env.secrets!" -ForegroundColor Green
} else {
    Write-Host "⚠️  No token provided. You can add it later by editing .env.secrets" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "🔐 Secrets setup complete!" -ForegroundColor Green
Write-Host ""
Write-Host "📋 Next steps:" -ForegroundColor Cyan
Write-Host "1. Make sure .env.secrets is in your .gitignore (it should be!)"
Write-Host "2. Run: docker-compose up --build -d"
Write-Host "3. Your emoji generation will work with the AI model!"
Write-Host ""
Write-Host "🚀 Ready to start generating custom emojis!" -ForegroundColor Magenta
