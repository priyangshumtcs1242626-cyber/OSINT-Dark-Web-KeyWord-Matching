# Automated Installation Script for Dark Web Intelligence System
# Run this script as Administrator in PowerShell

#Requires -RunAsAdministrator

param(
    [switch]$SkipPython,
    [switch]$SkipPostgres,
    [switch]$SkipRedis,
    [switch]$SkipTor,
    [switch]$SkipMinIO,
    [switch]$SkipGeckodriver,
    [switch]$SkipDocker,
    [switch]$SkipPackages,
    [switch]$QuickMode,
    [switch]$Help
)

$ErrorActionPreference = "Continue"
$Script:LogFile = "installation_log_$(Get-Date -Format 'yyyyMMdd_HHmmss').txt"
$Script:InstallationErrors = @()
$Script:ProjectRoot = "D:\Dark Web"

# Color output functions
function Write-ColorOutput($Message, $Color = "White") {
    Write-Host $Message -ForegroundColor $Color
    Add-Content -Path $Script:LogFile -Value "[$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')] $Message"
}

function Write-Success($Message) {
    Write-ColorOutput "[OK] $Message" "Green"
}

function Write-Error-Custom($Message) {
    Write-ColorOutput "[ERROR] $Message" "Red"
    $Script:InstallationErrors += $Message
}

function Write-Warning-Custom($Message) {
    Write-ColorOutput "[WARNING] $Message" "Yellow"
}

function Write-Info($Message) {
    Write-ColorOutput "[INFO] $Message" "Cyan"
}

function Write-Section($Message) {
    Write-Host "`n━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Magenta
    Write-Host "  $Message" -ForegroundColor Magenta
    Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━`n" -ForegroundColor Magenta
}

function Show-Help {
    @"
Dark Web Intelligence System - Automated Installer
==================================================

Usage: .\install.ps1 [OPTIONS]

Options:
  -SkipPython        Skip Python installation
  -SkipPostgres      Skip PostgreSQL installation
  -SkipRedis         Skip Redis/Memurai installation
  -SkipTor           Skip Tor installation
  -SkipMinIO         Skip MinIO installation
  -SkipGeckodriver   Skip Geckodriver installation
  -SkipDocker        Skip Docker Desktop installation
  -SkipPackages      Skip Python packages installation
  -QuickMode         Skip confirmations, use defaults
  -Help              Show this help message

Examples:
  # Full installation
  .\install.ps1

  # Skip already installed components
  .\install.ps1 -SkipPython -SkipPostgres

  # Quick automated installation
  .\install.ps1 -QuickMode

Note: This script requires Administrator privileges.
"@
    exit 0
}

function Test-Administrator {
    $currentUser = [Security.Principal.WindowsIdentity]::GetCurrent()
    $principal = New-Object Security.Principal.WindowsPrincipal($currentUser)
    return $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
}

function Test-Command($Command) {
    try {
        if (Get-Command $Command -ErrorAction SilentlyContinue) {
            return $true
        }
        return $false
    }
    catch {
        return $false
    }
}

function Test-Port($Port) {
    $connection = Test-NetConnection -ComputerName localhost -Port $Port -WarningAction SilentlyContinue
    return $connection.TcpTestSucceeded
}

function Install-Winget {
    if (Test-Command "winget") {
        Write-Success "Winget is already installed"
        return $true
    }

    Write-Info "Installing Winget (App Installer)..."
    try {
        $progressPreference = 'silentlyContinue'
        $latestWingetMsixBundleUri = $(Invoke-RestMethod https://api.github.com/repos/microsoft/winget-cli/releases/latest).assets.browser_download_url | Where-Object {$_.EndsWith(".msixbundle")}
        $latestWingetMsixBundle = $latestWingetMsixBundleUri.Split("/")[-1]
        
        Write-Info "Downloading winget to $env:TEMP\$latestWingetMsixBundle..."
        Invoke-WebRequest -Uri $latestWingetMsixBundleUri -OutFile "$env:TEMP\$latestWingetMsixBundle"
        Invoke-WebRequest -Uri https://aka.ms/Microsoft.VCLibs.x64.14.00.Desktop.appx -OutFile "$env:TEMP\Microsoft.VCLibs.x64.14.00.Desktop.appx"
        
        Add-AppxPackage "$env:TEMP\Microsoft.VCLibs.x64.14.00.Desktop.appx"
        Add-AppxPackage "$env:TEMP\$latestWingetMsixBundle"
        
        Write-Success "Winget installed successfully"
        return $true
    }
    catch {
        Write-Error-Custom "Failed to install Winget: $($_.Exception.Message)"
        return $false
    }
}

function Install-Python {
    Write-Section "Python 3.12 Installation"
    
    if (Test-Command "python") {
        $version = python --version 2>&1
        Write-Info "Python is already installed: $version"
        
        if ($version -match "3\.1[2-9]" -or $version -match "3\.[2-9][0-9]") {
            Write-Success "Python version is sufficient"
            return $true
        }
        else {
            Write-Warning-Custom "Python version is too old, installing Python 3.12..."
        }
    }

    Write-Info "Installing Python 3.12..."
    try {
        winget install Python.Python.3.12 --silent --accept-source-agreements --accept-package-agreements
        
        # Refresh environment variables
        $env:Path = [System.Environment]::GetEnvironmentVariable("Path","Machine") + ";" + [System.Environment]::GetEnvironmentVariable("Path","User")
        
        # Wait for installation
        Start-Sleep -Seconds 5
        
        if (Test-Command "python") {
            $version = python --version
            Write-Success "Python installed: $version"
            
            # Upgrade pip
            Write-Info "Upgrading pip..."
            python -m pip install --upgrade pip --quiet
            
            return $true
        }
        else {
            Write-Error-Custom "Python installation verification failed"
            return $false
        }
    }
    catch {
        Write-Error-Custom "Python installation failed: $($_.Exception.Message)"
        return $false
    }
}

function Install-PostgreSQL {
    Write-Section "PostgreSQL 15 Installation"
    
    # Check if PostgreSQL is already installed
    $pgService = Get-Service -Name "postgresql*" -ErrorAction SilentlyContinue
    if ($pgService) {
        Write-Success "PostgreSQL service found: $($pgService.Name)"
        return $true
    }

    Write-Info "Installing PostgreSQL 15..."
    try {
        # Using winget
        winget install PostgreSQL.PostgreSQL.15 --silent --accept-source-agreements --accept-package-agreements
        
        Write-Info "Waiting for PostgreSQL installation to complete..."
        Start-Sleep -Seconds 10
        
        # Verify installation
        $pgService = Get-Service -Name "postgresql*" -ErrorAction SilentlyContinue
        if ($pgService) {
            Write-Success "PostgreSQL installed successfully"
            Write-Warning-Custom "Please configure PostgreSQL manually:"
            Write-Host "  1. Set postgres user password"
            Write-Host "  2. Create database: darkweb_intel"
            Write-Host "  3. Create user: darkweb_user"
            Write-Host "  See INSTALLATION_GUIDE.md for details"
            return $true
        }
        else {
            Write-Error-Custom "PostgreSQL installation verification failed"
            return $false
        }
    }
    catch {
        Write-Error-Custom "PostgreSQL installation failed: $($_.Exception.Message)"
        Write-Info "Please install PostgreSQL manually from: https://www.postgresql.org/download/windows/"
        return $false
    }
}

function Install-Redis {
    Write-Section "Redis (Memurai) Installation"
    
    # Check if Memurai is already installed
    $redisService = Get-Service -Name "Memurai" -ErrorAction SilentlyContinue
    if ($redisService) {
        Write-Success "Memurai service found"
        return $true
    }

    Write-Info "Installing Memurai (Redis for Windows)..."
    try {
        winget install Memurai.Memurai --silent --accept-source-agreements --accept-package-agreements
        
        Start-Sleep -Seconds 5
        
        # Verify installation
        $redisService = Get-Service -Name "Memurai" -ErrorAction SilentlyContinue
        if ($redisService) {
            # Start service if not running
            if ($redisService.Status -ne "Running") {
                Start-Service Memurai
            }
            Write-Success "Memurai installed and running"
            return $true
        }
        else {
            Write-Error-Custom "Memurai installation verification failed"
            return $false
        }
    }
    catch {
        Write-Error-Custom "Memurai installation failed: $($_.Exception.Message)"
        Write-Info "Alternative: Use Docker for Redis (docker run -d -p 6379:6379 redis:7-alpine)"
        return $false
    }
}

function Install-Tor {
    Write-Section "Tor Installation"
    
    # Check if Tor is already installed
    if (Test-Path "C:\Tor\tor.exe") {
        Write-Success "Tor is already installed at C:\Tor"
        
        $torService = Get-Service -Name "tor" -ErrorAction SilentlyContinue
        if ($torService) {
            if ($torService.Status -ne "Running") {
                Start-Service tor
            }
            Write-Success "Tor service is running"
            return $true
        }
    }

    Write-Info "Downloading Tor Expert Bundle..."
    try {
        # Create Tor directory
        New-Item -ItemType Directory -Path "C:\Tor" -Force | Out-Null
        
        # Download Tor Expert Bundle
        $torUrl = "https://archive.torproject.org/tor-package-archive/torbrowser/13.0.1/tor-expert-bundle-windows-x86_64-13.0.1.tar.gz"
        $torZip = "$env:TEMP\tor-expert-bundle.tar.gz"
        
        Write-Info "Downloading from: $torUrl"
        Invoke-WebRequest -Uri $torUrl -OutFile $torZip -UseBasicParsing
        
        # Extract using tar (available in Windows 10+)
        Write-Info "Extracting Tor files..."
        tar -xzf $torZip -C "C:\Tor" --strip-components=1
        
        # Create data directory
        New-Item -ItemType Directory -Path "C:\Tor\Data" -Force | Out-Null
        
        # Create torrc configuration
        $torrcContent = @"
SocksPort 9050
ControlPort 9051
CookieAuthentication 1
DataDirectory C:\Tor\Data
Log notice file C:\Tor\Data\tor.log
"@
        $torrcContent | Out-File -FilePath "C:\Tor\torrc" -Encoding ASCII
        
        # Install as Windows service
        Write-Info "Installing Tor as Windows service..."
        & "C:\Tor\tor.exe" --service install -options -f "C:\Tor\torrc"
        
        # Start service
        Start-Service tor
        
        # Wait for Tor to start
        Start-Sleep -Seconds 5
        
        Write-Success "Tor installed and started successfully"
        return $true
    }
    catch {
        Write-Error-Custom "Tor installation failed: $($_.Exception.Message)"
        Write-Info "Please install Tor Browser manually from: https://www.torproject.org/download/"
        return $false
    }
}

function Install-MinIO {
    Write-Section "MinIO Installation"
    
    # Check if MinIO is already installed
    if (Test-Path "C:\MinIO\minio.exe") {
        Write-Success "MinIO is already installed at C:\MinIO"
        
        $minioService = Get-Service -Name "MinIO" -ErrorAction SilentlyContinue
        if ($minioService) {
            if ($minioService.Status -ne "Running") {
                Start-Service MinIO
            }
            Write-Success "MinIO service is running"
            return $true
        }
    }

    Write-Info "Installing MinIO..."
    try {
        # Create MinIO directory
        New-Item -ItemType Directory -Path "C:\MinIO" -Force | Out-Null
        New-Item -ItemType Directory -Path "C:\MinIO\data" -Force | Out-Null
        
        # Download MinIO
        Write-Info "Downloading MinIO server..."
        $minioUrl = "https://dl.min.io/server/minio/release/windows-amd64/minio.exe"
        Invoke-WebRequest -Uri $minioUrl -OutFile "C:\MinIO\minio.exe" -UseBasicParsing
        
        # Create startup script
        $startScript = @"
@echo off
set MINIO_ROOT_USER=minioadmin
set MINIO_ROOT_PASSWORD=minioadmin123
C:\MinIO\minio.exe server C:\MinIO\data --console-address ":9001"
"@
        $startScript | Out-File -FilePath "C:\MinIO\start-minio.bat" -Encoding ASCII
        
        # Download NSSM for service creation
        Write-Info "Downloading NSSM (service manager)..."
        $nssmUrl = "https://nssm.cc/release/nssm-2.24.zip"
        $nssmZip = "$env:TEMP\nssm.zip"
        Invoke-WebRequest -Uri $nssmUrl -OutFile $nssmZip -UseBasicParsing
        
        Expand-Archive -Path $nssmZip -DestinationPath "$env:TEMP\nssm" -Force
        Copy-Item "$env:TEMP\nssm\nssm-2.24\win64\nssm.exe" "C:\MinIO\nssm.exe" -Force
        
        # Install MinIO as service
        Write-Info "Installing MinIO as Windows service..."
        & "C:\MinIO\nssm.exe" install MinIO "C:\MinIO\start-minio.bat"
        & "C:\MinIO\nssm.exe" set MinIO AppDirectory "C:\MinIO"
        
        # Start service
        Start-Service MinIO
        
        Start-Sleep -Seconds 3
        
        Write-Success "MinIO installed and started successfully"
        Write-Info "MinIO Console: http://localhost:9001 (minioadmin / minioadmin123)"
        return $true
    }
    catch {
        Write-Error-Custom "MinIO installation failed: $($_.Exception.Message)"
        Write-Info "Alternative: Use Docker for MinIO (see docker-compose.yml)"
        return $false
    }
}

function Install-Geckodriver {
    Write-Section "Geckodriver Installation"
    
    # Check if geckodriver is already installed
    if (Test-Command "geckodriver") {
        $version = geckodriver --version 2>&1 | Select-Object -First 1
        Write-Success "Geckodriver is already installed: $version"
        return $true
    }

    Write-Info "Installing Geckodriver..."
    try {
        # Create WebDrivers directory
        New-Item -ItemType Directory -Path "C:\WebDrivers" -Force | Out-Null
        
        # Download latest geckodriver
        Write-Info "Fetching latest geckodriver release..."
        $releases = Invoke-RestMethod -Uri "https://api.github.com/repos/mozilla/geckodriver/releases/latest"
        $asset = $releases.assets | Where-Object { $_.name -like "*win64.zip" } | Select-Object -First 1
        
        if ($asset) {
            Write-Info "Downloading $($asset.name)..."
            Invoke-WebRequest -Uri $asset.browser_download_url -OutFile "$env:TEMP\geckodriver.zip" -UseBasicParsing
            
            # Extract
            Expand-Archive -Path "$env:TEMP\geckodriver.zip" -DestinationPath "C:\WebDrivers" -Force
            
            # Add to PATH
            $currentPath = [Environment]::GetEnvironmentVariable("Path", [EnvironmentVariableTarget]::Machine)
            if ($currentPath -notlike "*C:\WebDrivers*") {
                $newPath = $currentPath + ";C:\WebDrivers"
                [Environment]::SetEnvironmentVariable("Path", $newPath, [EnvironmentVariableTarget]::Machine)
                $env:Path += ";C:\WebDrivers"
            }
            
            Write-Success "Geckodriver installed successfully"
            
            # Install Firefox if not present
            if (-not (Test-Command "firefox")) {
                Write-Info "Installing Firefox..."
                winget install Mozilla.Firefox --silent --accept-source-agreements --accept-package-agreements
            }
            
            return $true
        }
        else {
            Write-Error-Custom "Could not find geckodriver release"
            return $false
        }
    }
    catch {
        Write-Error-Custom "Geckodriver installation failed: $($_.Exception.Message)"
        return $false
    }
}

function Install-Docker {
    Write-Section "Docker Desktop Installation"
    
    # Check if Docker is already installed
    if (Test-Command "docker") {
        $version = docker --version
        Write-Success "Docker is already installed: $version"
        return $true
    }

    Write-Info "Installing Docker Desktop..."
    Write-Warning-Custom "Docker Desktop requires a restart after installation"
    
    try {
        winget install Docker.DockerDesktop --silent --accept-source-agreements --accept-package-agreements
        
        Write-Success "Docker Desktop installation started"
        Write-Warning-Custom "Please restart your computer and run this script again to complete setup"
        return $true
    }
    catch {
        Write-Error-Custom "Docker Desktop installation failed: $($_.Exception.Message)"
        Write-Info "Please install Docker Desktop manually from: https://www.docker.com/products/docker-desktop"
        return $false
    }
}

function Setup-ProjectEnvironment {
    Write-Section "Project Environment Setup"
    
    # Navigate to project directory
    if (-not (Test-Path $Script:ProjectRoot)) {
        Write-Error-Custom "Project directory not found: $Script:ProjectRoot"
        return $false
    }
    
    Set-Location $Script:ProjectRoot
    Write-Info "Working directory: $Script:ProjectRoot"
    
    # Create virtual environment
    Write-Info "Creating Python virtual environment..."
    if (Test-Path "venv") {
        Write-Info "Virtual environment already exists"
    }
    else {
        python -m venv venv
        Write-Success "Virtual environment created"
    }
    
    # Activate virtual environment
    Write-Info "Activating virtual environment..."
    & ".\venv\Scripts\Activate.ps1"
    
    # Install Python packages
    if (-not $SkipPackages) {
        Write-Info "Installing Python packages (this may take 10-15 minutes)..."
        
        # Upgrade pip first
        python -m pip install --upgrade pip setuptools wheel --quiet
        
        # Install requirements
        Write-Info "Installing requirements from requirements.txt..."
        pip install -r requirements.txt --quiet
        
        if ($LASTEXITCODE -eq 0) {
            Write-Success "Python packages installed successfully"
        }
        else {
            Write-Error-Custom "Some Python packages failed to install"
            Write-Info "Try installing manually: pip install -r requirements.txt"
        }
    }
    
    # Create .env file
    if (-not (Test-Path ".env")) {
        Write-Info "Creating .env file from template..."
        Copy-Item ".env.example" ".env"
        Write-Success ".env file created"
        Write-Warning-Custom "Please edit .env file and set your configuration values"
    }
    else {
        Write-Info ".env file already exists"
    }
    
    # Generate secret keys
    Write-Info "Generating secret keys..."
    $secretKey = python -c "import secrets; print(secrets.token_urlsafe(32))"
    $jwtKey = python -c "import secrets; print(secrets.token_urlsafe(32))"
    $encKey = python -c "import secrets; print(secrets.token_urlsafe(32))"
    
    Write-Host "`nGenerated Secret Keys (add to .env file):" -ForegroundColor Yellow
    Write-Host "SECRET_KEY=$secretKey" -ForegroundColor Cyan
    Write-Host "JWT_SECRET_KEY=$jwtKey" -ForegroundColor Cyan
    Write-Host "DATA_ENCRYPTION_KEY=$encKey`n" -ForegroundColor Cyan
    
    # Create directories
    Write-Info "Creating required directories..."
    @("logs", "models", "evidence") | ForEach-Object {
        New-Item -ItemType Directory -Path $_ -Force | Out-Null
    }
    Write-Success "Directories created"
    
    return $true
}

function Initialize-Database {
    Write-Section "Database Initialization"
    
    Write-Info "Running database initialization script..."
    try {
        Set-Location $Script:ProjectRoot
        & ".\venv\Scripts\python.exe" "scripts\init_db.py"
        
        if ($LASTEXITCODE -eq 0) {
            Write-Success "Database initialized successfully"
            Write-Info "Default admin user created: admin / Admin@123456"
            return $true
        }
        else {
            Write-Error-Custom "Database initialization failed"
            Write-Info "Please ensure PostgreSQL is running and .env is configured correctly"
            return $false
        }
    }
    catch {
        Write-Error-Custom "Database initialization error: $($_.Exception.Message)"
        return $false
    }
}

function Download-NLPModels {
    Write-Section "NLP Models Download"
    
    Write-Info "Downloading transformer models (~500MB, may take 5-10 minutes)..."
    try {
        Set-Location $Script:ProjectRoot
        & ".\venv\Scripts\python.exe" "scripts\download_models.py"
        
        if ($LASTEXITCODE -eq 0) {
            Write-Success "NLP models downloaded successfully"
            return $true
        }
        else {
            Write-Error-Custom "NLP model download failed"
            return $false
        }
    }
    catch {
        Write-Error-Custom "NLP model download error: $($_.Exception.Message)"
        return $false
    }
}

function Test-Installation {
    Write-Section "Installation Verification"
    
    $allPassed = $true
    
    # Test Python
    Write-Info "Testing Python installation..."
    if (Test-Command "python") {
        $version = python --version
        Write-Success "Python: $version"
    }
    else {
        Write-Error-Custom "Python: NOT FOUND"
        $allPassed = $false
    }
    
    # Test PostgreSQL
    Write-Info "Testing PostgreSQL service..."
    $pgService = Get-Service -Name "postgresql*" -ErrorAction SilentlyContinue
    if ($pgService -and $pgService.Status -eq "Running") {
        Write-Success "PostgreSQL: Running ($($pgService.Name))"
    }
    else {
        Write-Error-Custom "PostgreSQL: Not running"
        $allPassed = $false
    }
    
    # Test Redis
    Write-Info "Testing Redis/Memurai service..."
    $redisService = Get-Service -Name "Memurai" -ErrorAction SilentlyContinue
    if ($redisService -and $redisService.Status -eq "Running") {
        Write-Success "Redis (Memurai): Running"
    }
    else {
        Write-Warning-Custom "Redis (Memurai): Not running (optional if using Docker)"
    }
    
    # Test Tor
    Write-Info "Testing Tor service..."
    $torService = Get-Service -Name "tor" -ErrorAction SilentlyContinue
    if ($torService -and $torService.Status -eq "Running") {
        Write-Success "Tor: Running"
    }
    else {
        Write-Warning-Custom "Tor: Not running"
    }
    
    # Test MinIO
    Write-Info "Testing MinIO service..."
    $minioService = Get-Service -Name "MinIO" -ErrorAction SilentlyContinue
    if ($minioService -and $minioService.Status -eq "Running") {
        Write-Success "MinIO: Running"
    }
    else {
        Write-Warning-Custom "MinIO: Not running (optional if using Docker)"
    }
    
    # Test Geckodriver
    Write-Info "Testing Geckodriver..."
    if (Test-Command "geckodriver") {
        $version = geckodriver --version 2>&1 | Select-Object -First 1
        Write-Success "Geckodriver: $version"
    }
    else {
        Write-Error-Custom "Geckodriver: NOT FOUND"
        $allPassed = $false
    }
    
    # Test Docker
    Write-Info "Testing Docker..."
    if (Test-Command "docker") {
        $version = docker --version
        Write-Success "Docker: $version"
    }
    else {
        Write-Warning-Custom "Docker: NOT FOUND (optional, can run services manually)"
    }
    
    # Test port availability
    Write-Info "Testing port availability..."
    $ports = @{
        8000 = "FastAPI"
        5432 = "PostgreSQL"
        6379 = "Redis"
        9050 = "Tor SOCKS"
        9000 = "MinIO"
    }
    
    foreach ($port in $ports.Keys) {
        if (Test-Port $port) {
            Write-Success "Port $port ($($ports[$port])): In use (service running)"
        }
        else {
            Write-Info "Port $port ($($ports[$port])): Available"
        }
    }
    
    return $allPassed
}

function Show-Summary {
    Write-Section "Installation Summary"
    
    if ($Script:InstallationErrors.Count -eq 0) {
        Write-Success "All components installed successfully!"
    }
    else {
        Write-Warning-Custom "Installation completed with errors:"
        foreach ($error in $Script:InstallationErrors) {
            Write-Host "  - $error" -ForegroundColor Red
        }
    }
    
    Write-Host "`n━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Cyan
    Write-Host "  Next Steps" -ForegroundColor Cyan
    Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "1. Edit .env file with your configuration" -ForegroundColor Yellow
    Write-Host "   - Set SECRET_KEY, JWT_SECRET_KEY, DATA_ENCRYPTION_KEY" -ForegroundColor Gray
    Write-Host "   - Configure database connection string" -ForegroundColor Gray
    Write-Host ""
    Write-Host "2. Initialize database (if not done automatically):" -ForegroundColor Yellow
    Write-Host "   python scripts\init_db.py" -ForegroundColor Gray
    Write-Host ""
    Write-Host "3. Download NLP models (if not done automatically):" -ForegroundColor Yellow
    Write-Host "   python scripts\download_models.py" -ForegroundColor Gray
    Write-Host ""
    Write-Host "4. Start the application:" -ForegroundColor Yellow
    Write-Host "   Option A - Docker Compose:" -ForegroundColor Gray
    Write-Host "     docker-compose up -d" -ForegroundColor Gray
    Write-Host ""
    Write-Host "   Option B - Manual:" -ForegroundColor Gray
    Write-Host "     uvicorn backend.main:app --reload" -ForegroundColor Gray
    Write-Host ""
    Write-Host "5. Access the application:" -ForegroundColor Yellow
    Write-Host "   API Documentation: http://localhost:8000/docs" -ForegroundColor Gray
    Write-Host "   Health Check: http://localhost:8000/health" -ForegroundColor Gray
    Write-Host "   MinIO Console: http://localhost:9001" -ForegroundColor Gray
    Write-Host ""
    Write-Host "6. Read the documentation:" -ForegroundColor Yellow
    Write-Host "   - USAGE_GUIDE.md - How to use the system" -ForegroundColor Gray
    Write-Host "   - DEPLOYMENT_CHECKLIST.md - Production deployment" -ForegroundColor Gray
    Write-Host "   - TROUBLESHOOTING.md - Common issues" -ForegroundColor Gray
    Write-Host "   - LEGAL_NOTICE.md - Legal requirements" -ForegroundColor Gray
    Write-Host ""
    Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "Installation log saved to: $Script:LogFile" -ForegroundColor Cyan
    Write-Host ""
}

# ============================================================================
# Main Installation Flow
# ============================================================================

function Main {
    # Show help if requested
    if ($Help) {
        Show-Help
    }

    # Check administrator privileges
    if (-not (Test-Administrator)) {
        Write-Error-Custom "This script must be run as Administrator!"
        Write-Host "Right-click PowerShell and select 'Run as Administrator'" -ForegroundColor Yellow
        exit 1
    }

    $banner = @"
╔════════════════════════════════════════════════════════════════════╗
║                                                                    ║
║      Dark Web Intelligence & Monitoring System                    ║
║              Automated Installation Script                        ║
║                                                                    ║
║      Version: 1.0.0                                               ║
║      Date: October 2025                                           ║
║                                                                    ║
╚════════════════════════════════════════════════════════════════════╝
"@
    Write-Host $banner -ForegroundColor Magenta

    Write-Host ""
    Write-Info "Starting installation process..."
    Write-Info "Installation log: $Script:LogFile"
    Write-Host ""

    if (-not $QuickMode) {
        Write-Warning-Custom "This script will install multiple components on your system."
        $confirm = Read-Host "Continue? (Y/N)"
        if ($confirm -ne 'Y' -and $confirm -ne 'y') {
            Write-Info "Installation cancelled by user"
            exit 0
        }
    }

    # Install Winget (required for other installations)
    Install-Winget

    # Component installations
    if (-not $SkipPython) { Install-Python }
    if (-not $SkipPostgres) { Install-PostgreSQL }
    if (-not $SkipRedis) { Install-Redis }
    if (-not $SkipTor) { Install-Tor }
    if (-not $SkipMinIO) { Install-MinIO }
    if (-not $SkipGeckodriver) { Install-Geckodriver }
    if (-not $SkipDocker) { Install-Docker }

    # Project setup
    Setup-ProjectEnvironment

    # Database and models (only if not skipping packages)
    if (-not $SkipPackages) {
        # Wait for user to configure .env
        if (-not $QuickMode) {
            Write-Host ""
            Write-Warning-Custom "Please configure .env file before continuing"
            Write-Host "Press any key when ready to initialize database..." -ForegroundColor Yellow
            $null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
        }

        Initialize-Database
        Download-NLPModels
    }

    # Test installation
    Test-Installation

    # Show summary
    Show-Summary
}

# Run main installation
Main
