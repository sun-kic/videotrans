# VideoTrans Conda Setup Script

Write-Host "VideoTrans Setup (Conda)" -ForegroundColor Green
Write-Host "=========================" -ForegroundColor Green
Write-Host ""

# Check Conda
Write-Host "Checking Conda installation..." -ForegroundColor Yellow
$condaVersion = conda --version 2>&1
if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ Conda found: $condaVersion" -ForegroundColor Green
} else {
    Write-Host "✗ Conda not found. Please install Anaconda or Miniconda." -ForegroundColor Red
    Write-Host "  Download from: https://docs.conda.io/en/latest/miniconda.html" -ForegroundColor Yellow
    exit 1
}

# Check FFmpeg (conda will install it, but check if already available)
Write-Host ""
Write-Host "Checking FFmpeg installation..." -ForegroundColor Yellow
$ffmpegVersion = ffmpeg -version 2>&1 | Select-Object -First 1
if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ FFmpeg found: $ffmpegVersion" -ForegroundColor Green
} else {
    Write-Host "⚠ FFmpeg not found in system PATH, will be installed via conda" -ForegroundColor Yellow
}

# Create or update conda environment
Write-Host ""
$envExists = conda env list | Select-String -Pattern "^videotrans\s"
if ($envExists) {
    Write-Host "Conda environment 'videotrans' already exists" -ForegroundColor Yellow
    $response = Read-Host "Update existing environment? (y/n)"
    if ($response -eq 'y' -or $response -eq 'Y') {
        Write-Host "Updating environment..." -ForegroundColor Yellow
        conda env update -f environment.yml --prune
    } else {
        Write-Host "Skipping environment update" -ForegroundColor Yellow
    }
} else {
    Write-Host "Creating conda environment 'videotrans' with Python 3.10..." -ForegroundColor Yellow
    conda env create -f environment.yml
}

if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ Conda environment ready" -ForegroundColor Green
} else {
    Write-Host "✗ Failed to create/update conda environment" -ForegroundColor Red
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
Write-Host "   notepad .env" -ForegroundColor Cyan
Write-Host ""
Write-Host "2. Activate conda environment:" -ForegroundColor White
Write-Host "   conda activate videotrans" -ForegroundColor Cyan
Write-Host ""
Write-Host "3. Run the tool:" -ForegroundColor White
Write-Host "   python -m videotrans.main translate --help" -ForegroundColor Cyan
Write-Host ""
Write-Host "Note: Always activate the conda environment before using the tool." -ForegroundColor Yellow
Write-Host ""
