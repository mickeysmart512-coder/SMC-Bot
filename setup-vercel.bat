@echo off
REM Quick setup script for Vercel deployment (Windows)

echo 🚀 Setting up SMC Bot for Vercel...

REM Check if Node.js is installed
where node >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo ❌ Node.js is not installed. Please install it from https://nodejs.org
    exit /b 1
)

REM Install Vercel CLI
echo 📦 Installing Vercel CLI...
npm install -g vercel

REM Create .env.local from template
if not exist .env.local (
    echo 📝 Creating .env.local...
    copy .env.example .env.local
    echo ⚠️  Please edit .env.local with your Deriv APP_ID
)

echo.
echo ✅ Setup complete!
echo.
echo Next steps:
echo 1. Edit .env.local with your Deriv APP_ID
echo 2. Test locally: python api/index.py
echo 3. Deploy: vercel --prod
echo.
echo For more details, see VERCEL_DEPLOYMENT.md
