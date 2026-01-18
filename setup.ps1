# VideoTrans Setup Script
# Run this script to set up the project

Write-Host "VideoTrans Setup" -ForegroundColor Green
Write-Host "================" -ForegroundColor Green
Write-Host ""

# Check Python
Write-Host "Checking Python installation..." -ForegroundColor Yellow
$pythonVersion = python --version 2>&1
if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ Python found: $pythonVersion" -ForegroundColor Green
} else {
    Write-Host "✗ Python not found. Please install Python 3.8 or higher." -ForegroundColor Red
    exit 1
}

# Check FFmpeg
Write-Host "Checking FFmpeg installation..." -ForegroundColor Yellow
$ffmpegVersion = ffmpeg -version 2>&1 | Select-Object -First 1
if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ FFmpeg found: $ffmpegVersion" -ForegroundColor Green
} else {
    Write-Host "✗ FFmpeg not found. Please install FFmpeg." -ForegroundColor Red
    Write-Host "  Download from: https://ffmpeg.org/download.html" -ForegroundColor Yellow
    exit 1
}

# Create virtual environment
Write-Host ""
if (Test-Path "venv") {
    Write-Host "✓ Virtual environment already exists" -ForegroundColor Green
} else {
    Write-Host "Creating Python virtual environment..." -ForegroundColor Yellow
    python -m venv venv
    
    if ($LASTEXITCODE -eq 0) {
        Write-Host "✓ Virtual environment created" -ForegroundColor Green
    } else {
        Write-Host "✗ Failed to create virtual environment" -ForegroundColor Red
        exit 1
    }
}

# Activate virtual environment and install dependencies
Write-Host ""
Write-Host "Installing Python dependencies in virtual environment..." -ForegroundColor Yellow

# Activate venv and install
& ".\venv\Scripts\Activate.ps1"
pip install -r requirements.txt

if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ Dependencies installed successfully" -ForegroundColor Green
} else {
    Write-Host "✗ Failed to install dependencies" -ForegroundColor Red
    deactivate
    exit 1
}

# Create .env file if it doesn't exist
Write-Host ""
if (Test-Path ".env") {
    Write-Host "✓ .env file already exists" -ForegroundColor Green
} else {
    Write-Host "Creating .env file from template..." -ForegroundColor Yellow
    Copy-Item ".env.example" ".env"
    Write-Host "✓ .env file created. Please edit it and add your OPENAI_API_KEY" -ForegroundColor Green
}

# Create output directories
Write-Host ""
Write-Host "Creating output directories..." -ForegroundColor Yellow
New-Item -ItemType Directory -Force -Path "output" | Out-Null
New-Item -ItemType Directory -Force -Path "temp" | Out-Null
Write-Host "✓ Directories created" -ForegroundColor Green

Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host "Setup complete!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Yellow
Write-Host "1. Edit .env file and set your OPENAI_API_KEY" -ForegroundColor White
Write-Host "2. Activate virtual environment:" -ForegroundColor White
Write-Host "   .\venv\Scripts\Activate.ps1" -ForegroundColor Cyan
Write-Host "3. Run the tool:" -ForegroundColor White
Write-Host "   python -m videotrans.main translate --help" -ForegroundColor Cyan
Write-Host ""
Write-Host "Note: Always activate the virtual environment before using the tool." -ForegroundColor Yellow
Write-Host ""
