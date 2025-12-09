#!/bin/bash
# Quick setup script for Vercel deployment

echo "🚀 Setting up SMC Bot for Vercel..."

# Check if Node.js is installed
if ! command -v node &> /dev/null; then
    echo "❌ Node.js is not installed. Please install it from https://nodejs.org"
    exit 1
fi

# Check if npm is installed
if ! command -v npm &> /dev/null; then
    echo "❌ npm is not installed. Please install Node.js"
    exit 1
fi

# Install Vercel CLI
echo "📦 Installing Vercel CLI..."
npm install -g vercel

# Create .env.local from template
if [ ! -f .env.local ]; then
    echo "📝 Creating .env.local..."
    cp .env.example .env.local
    echo "⚠️  Please edit .env.local with your Deriv APP_ID"
fi

echo ""
echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "1. Edit .env.local with your Deriv APP_ID"
echo "2. Test locally: python api/index.py"
echo "3. Deploy: vercel --prod"
echo ""
echo "For more details, see VERCEL_DEPLOYMENT.md"
