#Requires -RunAsAdministrator

<#
.SYNOPSIS
    Automated Installation Script for Dark Web Intelligence & Monitoring System
.DESCRIPTION
    This script automates the installation of all required components except PostgreSQL.
    Run this script as Administrator.
.NOTES
    Version: 1.0.0
    Excludes: PostgreSQL (install manually)
#>

# Color output functions
function Write-Success { param($Message) Write-Host "OK $Message" -ForegroundColor Green }
function Write-Info { param($Message) Write-Host "INFO $Message" -ForegroundColor Cyan }
function Write-Warning { param($Message) Write-Host "WARN $Message" -ForegroundColor Yellow }
function Write-ErrorMsg { param($Message) Write-Host "ERROR $Message" -ForegroundColor Red }

# Error handling
$ErrorActionPreference = "Continue"
$ProgressPreference = 'SilentlyContinue'

# Track installation status
$script:installationStatus = @{
    "Winget" = $false
    "Python" = $false
    "VisualCPP" = $false
    "Redis" = $false
    "Tor" = $false
    "MinIO" = $false
    "Firefox" = $false
    "Geckodriver" = $false
    "Docker" = $false
    "PythonEnv" = $false
    "ProjectInit" = $false
}

# Configuration
$INSTALL_DIR = "C:\DarkWebIntel"
$PROJECT_DIR = "D:\Dark Web"
$TOR_DIR = "C:\Tor"
$MINIO_DIR = "C:\MinIO"
$WEBDRIVERS_DIR = "C:\WebDrivers"
$PYTHON_VERSION = "3.12"

# Create log file
$LOG_FILE = "$PROJECT_DIR\installation_log_$(Get-Date -Format 'yyyyMMdd_HHmmss').txt"
Start-Transcript -Path $LOG_FILE

Write-Host ""
Write-Host "============================================" -ForegroundColor Magenta
Write-Host "Dark Web Intelligence System - Auto Installer" -ForegroundColor Magenta
Write-Host "============================================" -ForegroundColor Magenta
Write-Host ""

# Check if running as Administrator
$currentPrincipal = New-Object Security.Principal.WindowsPrincipal([Security.Principal.WindowsIdentity]::GetCurrent())
if (-not $currentPrincipal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
    Write-ErrorMsg "This script must be run as Administrator!"
    exit 1
}

# Check Windows version
$osInfo = Get-CimInstance -ClassName Win32_OperatingSystem
Write-Info "OS: $($osInfo.Caption) Build $($osInfo.BuildNumber)"

if ($osInfo.BuildNumber -lt 18362) {
    Write-Warning "Windows 10 build 1903+ or Windows 11 is recommended"
}

# ============================================
# 1. INSTALL WINGET (if not present)
# ============================================
Write-Host ""
Write-Host "[1/10] Checking Windows Package Manager (winget)..." -ForegroundColor Yellow

try {
    $wingetVersion = winget --version 2>&1
    if ($LASTEXITCODE -eq 0) {
        Write-Success "winget is already installed: $wingetVersion"
        $script:installationStatus["Winget"] = $true
    } else {
        throw "winget not found"
    }
} catch {
    try {
        Write-Info "Installing winget..."
        
        # Install App Installer which includes winget
        $progressPreference = 'silentlyContinue'
        Invoke-WebRequest -Uri https://aka.ms/getwinget -OutFile "$env:TEMP\Microsoft.DesktopAppInstaller.msixbundle"
        Add-AppxPackage -Path "$env:TEMP\Microsoft.DesktopAppInstaller.msixbundle"
        
        Write-Success "winget installed successfully"
        $script:installationStatus["Winget"] = $true
    } catch {
        Write-ErrorMsg "Failed to install winget: $_"
        Write-Warning "Continuing with manual installations..."
    }
}

# ============================================
# 2. INSTALL PYTHON 3.12
# ============================================
Write-Host ""
Write-Host "[2/10] Installing Python 3.12..." -ForegroundColor Yellow

try {
    $pythonVersion = python --version 2>&1
    if ($pythonVersion -match "Python 3\.12") {
        Write-Success "Python 3.12 is already installed: $pythonVersion"
        $script:installationStatus["Python"] = $true
    } else {
        throw "Different Python version found"
    }
} catch {
    try {
        Write-Info "Installing Python 3.12..."
        
        if ($script:installationStatus["Winget"]) {
            winget install --id Python.Python.3.12 --silent --accept-package-agreements --accept-source-agreements
        } else {
            Write-Warning "Winget not available. Please install Python 3.12 manually from python.org"
            Write-Info "Continuing with other installations..."
        }
        
        # Refresh PATH
        $env:Path = [System.Environment]::GetEnvironmentVariable("Path", "Machine") + ";" + [System.Environment]::GetEnvironmentVariable("Path", "User")
        
        # Verify installation
        $pythonVersion = python --version 2>&1
        if ($pythonVersion -match "Python 3\.12") {
            Write-Success "Python 3.12 installed successfully"
            $script:installationStatus["Python"] = $true
        }
    } catch {
        Write-ErrorMsg "Failed to install Python: $_"
        Write-Warning "Some features may not work without Python"
    }
}

# Upgrade pip only if Python is installed
if ($script:installationStatus["Python"]) {
    try {
        Write-Info "Upgrading pip..."
        python -m pip install --upgrade pip setuptools wheel --quiet
        Write-Success "pip upgraded"
    } catch {
        Write-Warning "Failed to upgrade pip: $_"
    }
}

# ============================================
# 3. INSTALL VISUAL C++ BUILD TOOLS
# ============================================
Write-Host ""
Write-Host "[3/10] Installing Visual C++ Build Tools..." -ForegroundColor Yellow

try {
    $vcInstalled = Get-WmiObject -Class Win32_Product | Where-Object { $_.Name -like "*Visual Studio*Build Tools*" }
    if ($vcInstalled) {
        Write-Success "Visual C++ Build Tools already installed"
        $script:installationStatus["VisualCPP"] = $true
    } else {
        if ($script:installationStatus["Winget"]) {
            Write-Info "Installing Visual C++ Build Tools (this may take 10-15 minutes)..."
            winget install --id Microsoft.VisualStudio.2022.BuildTools --silent --accept-package-agreements --accept-source-agreements --override "--quiet --wait --add Microsoft.VisualStudio.Workload.VCTools;includeRecommended"
            Write-Success "Visual C++ Build Tools installed"
            $script:installationStatus["VisualCPP"] = $true
        } else {
            Write-Warning "Winget not available. Please install Visual C++ Build Tools manually"
        }
    }
} catch {
    Write-ErrorMsg "Failed to install Visual C++ Build Tools: $_"
    Write-Warning "Some Python packages may fail to compile"
}

# ============================================
# 4. INSTALL REDIS (Memurai)
# ============================================
Write-Host ""
Write-Host "[4/10] Installing Redis (Memurai)..." -ForegroundColor Yellow

try {
    $memuraiService = Get-Service -Name "Memurai" -ErrorAction SilentlyContinue
    if ($memuraiService) {
        Write-Success "Memurai is already installed"
        $script:installationStatus["Redis"] = $true
    } else {
        if ($script:installationStatus["Winget"]) {
            Write-Info "Installing Memurai..."
            winget install --id Memurai.Memurai --silent --accept-package-agreements --accept-source-agreements
            
            Start-Sleep -Seconds 5
            Start-Service Memurai -ErrorAction SilentlyContinue
            Write-Success "Memurai installed and started"
            $script:installationStatus["Redis"] = $true
        } else {
            Write-Warning "Winget not available. Please install Memurai manually from memurai.com"
        }
    }
    
    # Verify Memurai is running
    $memuraiStatus = Get-Service -Name "Memurai" -ErrorAction SilentlyContinue
    if ($memuraiStatus -and $memuraiStatus.Status -eq "Running") {
        Write-Success "Memurai service is running"
        $script:installationStatus["Redis"] = $true
    } elseif ($memuraiStatus) {
        Write-Warning "Memurai service is not running. Starting..."
        Start-Service Memurai -ErrorAction SilentlyContinue
    }
} catch {
    Write-ErrorMsg "Failed to install/start Memurai: $_"
    Write-Warning "Redis functionality will not be available"
}

# ============================================
# 5. INSTALL TOR
# ============================================
Write-Host ""
Write-Host "[5/10] Installing Tor..." -ForegroundColor Yellow

try {
    if (Test-Path "$TOR_DIR\tor.exe") {
        Write-Success "Tor is already installed"
        $script:installationStatus["Tor"] = $true
    } else {
        Write-Info "Downloading Tor Expert Bundle..."
        
        # Create Tor directory
        New-Item -ItemType Directory -Path $TOR_DIR -Force | Out-Null
        
        # Download Tor Expert Bundle
        $torUrl = "https://archive.torproject.org/tor-package-archive/torbrowser/13.0/tor-expert-bundle-windows-x86_64-13.0.tar.gz"
        $torZip = "$env:TEMP\tor-expert-bundle.tar.gz"
        
        Invoke-WebRequest -Uri $torUrl -OutFile $torZip
        
        # Extract using tar (built into Windows 10+)
        Write-Info "Extracting Tor..."
        tar -xzf $torZip -C $TOR_DIR
        
        # Move files from Tor\tor to Tor\
        if (Test-Path "$TOR_DIR\Tor") {
            Get-ChildItem "$TOR_DIR\Tor" | Move-Item -Destination $TOR_DIR -Force
            Remove-Item "$TOR_DIR\Tor" -Recurse -Force
        }
        
        # Create Data directory
        New-Item -ItemType Directory -Path "$TOR_DIR\Data" -Force | Out-Null
        
        # Create torrc configuration
        $torrcContent = @"
SocksPort 9050
ControlPort 9051
CookieAuthentication 1
DataDirectory $TOR_DIR\Data
Log notice file $TOR_DIR\Data\tor.log
"@
        $torrcContent | Out-File -FilePath "$TOR_DIR\torrc" -Encoding ASCII
        
        Write-Success "Tor extracted and configured"
        $script:installationStatus["Tor"] = $true
    }
    
    # Install Tor as Windows Service using NSSM
    Write-Info "Installing Tor as Windows Service..."
    
    # Download NSSM if not present
    if (-not (Test-Path "$TOR_DIR\nssm.exe")) {
        $nssmUrl = "https://nssm.cc/release/nssm-2.24.zip"
        $nssmZip = "$env:TEMP\nssm.zip"
        
        Invoke-WebRequest -Uri $nssmUrl -OutFile $nssmZip
        Expand-Archive -Path $nssmZip -DestinationPath $env:TEMP -Force
        Copy-Item "$env:TEMP\nssm-2.24\win64\nssm.exe" -Destination "$TOR_DIR\nssm.exe"
    }
    
    # Install Tor service if not exists
    $torService = Get-Service -Name "Tor" -ErrorAction SilentlyContinue
    if (-not $torService) {
        & "$TOR_DIR\nssm.exe" install Tor "$TOR_DIR\tor.exe" "-f `"$TOR_DIR\torrc`""
        & "$TOR_DIR\nssm.exe" set Tor AppDirectory "$TOR_DIR"
        & "$TOR_DIR\nssm.exe" set Tor DisplayName "Tor Service"
        & "$TOR_DIR\nssm.exe" set Tor Description "The Onion Router - Anonymity Network"
        Start-Service Tor -ErrorAction SilentlyContinue
        Write-Success "Tor service installed and started"
        $script:installationStatus["Tor"] = $true
    } else {
        if ($torService.Status -ne "Running") {
            Start-Service Tor -ErrorAction SilentlyContinue
        }
        Write-Success "Tor service is running"
        $script:installationStatus["Tor"] = $true
    }
} catch {
    Write-ErrorMsg "Failed to install Tor: $_"
    Write-Warning "Tor functionality will not be available"
}

# ============================================
# 6. INSTALL MINIO
# ============================================
Write-Host ""
Write-Host "[6/10] Installing MinIO..." -ForegroundColor Yellow

try {
    if (Test-Path "$MINIO_DIR\minio.exe") {
        Write-Success "MinIO is already installed"
        $script:installationStatus["MinIO"] = $true
    } else {
        Write-Info "Downloading MinIO..."
        
        New-Item -ItemType Directory -Path $MINIO_DIR -Force | Out-Null
        New-Item -ItemType Directory -Path "$MINIO_DIR\data" -Force | Out-Null
        
        # Download MinIO
        Invoke-WebRequest -Uri "https://dl.min.io/server/minio/release/windows-amd64/minio.exe" -OutFile "$MINIO_DIR\minio.exe"
        
        Write-Success "MinIO downloaded"
        $script:installationStatus["MinIO"] = $true
    }
    
    # Create MinIO startup script
    $minioScript = @"
@echo off
set MINIO_ROOT_USER=minioadmin
set MINIO_ROOT_PASSWORD=minioadmin123
$MINIO_DIR\minio.exe server $MINIO_DIR\data --console-address ":9001"
"@
    $minioScript | Out-File -FilePath "$MINIO_DIR\start-minio.bat" -Encoding ASCII
    
    # Install MinIO as service
    $minioService = Get-Service -Name "MinIO" -ErrorAction SilentlyContinue
    if (-not $minioService) {
        Write-Info "Installing MinIO as Windows Service..."
        
        if (-not (Test-Path "$MINIO_DIR\nssm.exe")) {
            if (Test-Path "$TOR_DIR\nssm.exe") {
                Copy-Item "$TOR_DIR\nssm.exe" -Destination "$MINIO_DIR\nssm.exe"
            } else {
                Write-Warning "NSSM not found. MinIO service installation skipped"
            }
        }
        
        if (Test-Path "$MINIO_DIR\nssm.exe") {
            & "$MINIO_DIR\nssm.exe" install MinIO "$MINIO_DIR\start-minio.bat"
            & "$MINIO_DIR\nssm.exe" set MinIO AppDirectory "$MINIO_DIR"
            & "$MINIO_DIR\nssm.exe" set MinIO DisplayName "MinIO Object Storage"
            Start-Service MinIO -ErrorAction SilentlyContinue
            Write-Success "MinIO service installed and started"
            $script:installationStatus["MinIO"] = $true
        }
    } else {
        if ($minioService.Status -ne "Running") {
            Start-Service MinIO -ErrorAction SilentlyContinue
        }
        Write-Success "MinIO service is running"
        $script:installationStatus["MinIO"] = $true
    }
} catch {
    Write-ErrorMsg "Failed to install MinIO: $_"
    Write-Warning "Object storage functionality will not be available"
}

# ============================================
# 7. INSTALL FIREFOX & GECKODRIVER
# ============================================
Write-Host ""
Write-Host "[7/10] Installing Firefox & Geckodriver..." -ForegroundColor Yellow

# Install Firefox
try {
    $firefoxVersion = firefox --version 2>&1
    if ($LASTEXITCODE -eq 0) {
        Write-Success "Firefox is already installed: $firefoxVersion"
        $script:installationStatus["Firefox"] = $true
    } else {
        throw "Firefox not found"
    }
} catch {
    try {
        if ($script:installationStatus["Winget"]) {
            Write-Info "Installing Firefox..."
            winget install --id Mozilla.Firefox --silent --accept-package-agreements --accept-source-agreements
            
            # Refresh PATH
            $env:Path = [System.Environment]::GetEnvironmentVariable("Path", "Machine") + ";" + [System.Environment]::GetEnvironmentVariable("Path", "User")
            
            Write-Success "Firefox installed"
            $script:installationStatus["Firefox"] = $true
        } else {
            Write-Warning "Winget not available. Please install Firefox manually from mozilla.org"
        }
    } catch {
        Write-ErrorMsg "Failed to install Firefox: $_"
        Write-Warning "Web scraping functionality may be limited"
    }
}

# Install Geckodriver
try {
    if (Test-Path "$WEBDRIVERS_DIR\geckodriver.exe") {
        Write-Success "Geckodriver is already installed"
        $script:installationStatus["Geckodriver"] = $true
    } else {
        Write-Info "Installing Geckodriver..."
        
        New-Item -ItemType Directory -Path $WEBDRIVERS_DIR -Force | Out-Null
        
        # Download latest geckodriver
        $geckodriverUrl = "https://github.com/mozilla/geckodriver/releases/download/v0.34.0/geckodriver-v0.34.0-win64.zip"
        $geckodriverZip = "$env:TEMP\geckodriver.zip"
        
        Invoke-WebRequest -Uri $geckodriverUrl -OutFile $geckodriverZip
        Expand-Archive -Path $geckodriverZip -DestinationPath $WEBDRIVERS_DIR -Force
        
        Write-Success "Geckodriver installed"
        $script:installationStatus["Geckodriver"] = $true
    }
    
    # Add to PATH
    $currentPath = [Environment]::GetEnvironmentVariable("Path", "Machine")
    if ($currentPath -notlike "*$WEBDRIVERS_DIR*") {
        [Environment]::SetEnvironmentVariable("Path", "$currentPath;$WEBDRIVERS_DIR", "Machine")
        $env:Path += ";$WEBDRIVERS_DIR"
        Write-Success "Geckodriver added to PATH"
    }
} catch {
    Write-ErrorMsg "Failed to install Geckodriver: $_"
    Write-Warning "Selenium web automation may not work"
}

# ============================================
# 8. INSTALL DOCKER DESKTOP
# ============================================
Write-Host ""
Write-Host "[8/10] Installing Docker Desktop..." -ForegroundColor Yellow

try {
    $dockerVersion = docker --version 2>&1
    if ($LASTEXITCODE -eq 0) {
        Write-Success "Docker is already installed: $dockerVersion"
        $script:installationStatus["Docker"] = $true
    } else {
        throw "Docker not found"
    }
} catch {
    try {
        if ($script:installationStatus["Winget"]) {
            Write-Info "Installing Docker Desktop..."
            Write-Warning "Docker Desktop installation requires a system restart!"
            
            winget install --id Docker.DockerDesktop --silent --accept-package-agreements --accept-source-agreements
            
            Write-Success "Docker Desktop installed"
            Write-Warning "Please restart your computer and run the script again to continue"
            
            $restart = Read-Host "Restart now? (Y/N)"
            if ($restart -eq "Y" -or $restart -eq "y") {
                Stop-Transcript
                Restart-Computer
                exit
            }
        } else {
            Write-Warning "Winget not available. Please install Docker Desktop manually from docker.com"
        }
    } catch {
        Write-ErrorMsg "Failed to install Docker Desktop: $_"
        Write-Warning "Container functionality will not be available"
    }
}

# ============================================
# 9. SETUP PYTHON ENVIRONMENT
# ============================================
Write-Host ""
Write-Host "[9/10] Setting up Python Environment..." -ForegroundColor Yellow

if (-not $script:installationStatus["Python"]) {
    Write-Warning "Python is not installed. Skipping Python environment setup."
    Write-Info "Please install Python 3.12 manually and run this script again"
} else {
    try {
        # Navigate to project directory
        Set-Location $PROJECT_DIR
        
        # Enable long paths
        Write-Info "Enabling long path support..."
        try {
            New-ItemProperty -Path "HKLM:\SYSTEM\CurrentControlSet\Control\FileSystem" `
                -Name "LongPathsEnabled" -Value 1 -PropertyType DWORD -Force | Out-Null
            Write-Success "Long paths enabled"
        } catch {
            Write-Warning "Long paths may already be enabled"
        }
        
        # Create virtual environment
        if (Test-Path "venv") {
            Write-Success "Virtual environment already exists"
            $script:installationStatus["PythonEnv"] = $true
        } else {
            Write-Info "Creating virtual environment..."
            python -m venv venv
            Write-Success "Virtual environment created"
            $script:installationStatus["PythonEnv"] = $true
        }
        
        # Set execution policy for current user
        Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser -Force
        
        # Activate virtual environment and install packages
        Write-Info "Installing Python packages (this may take 10-15 minutes)..."
        & ".\venv\Scripts\Activate.ps1"
        
        # Install requirements
        try {
            pip install --upgrade pip setuptools wheel --quiet
            pip install -r requirements.txt --quiet
            Write-Success "Python packages installed"
            $script:installationStatus["PythonEnv"] = $true
        } catch {
            Write-ErrorMsg "Failed to install some Python packages: $_"
            Write-Warning "Try running: pip install -r requirements.txt manually"
        }
    } catch {
        Write-ErrorMsg "Failed to setup Python environment: $_"
        Write-Warning "You may need to setup the Python environment manually"
    }
}

# ============================================
# 10. PROJECT INITIALIZATION
# ============================================
Write-Host ""
Write-Host "[10/10] Initializing Project..." -ForegroundColor Yellow

try {
    # Create required directories
    $directories = @("logs", "models", "evidence", "data", "screenshots", "html_archives")
    foreach ($dir in $directories) {
        if (-not (Test-Path $dir)) {
            New-Item -ItemType Directory -Path $dir -Force | Out-Null
            Write-Info "Created directory: $dir"
        }
    }
    
    # Copy .env.example to .env if not exists
    if (-not (Test-Path ".env")) {
        if (Test-Path ".env.example") {
            Copy-Item ".env.example" ".env"
            Write-Success "Created .env file from .env.example"
            Write-Warning "Please edit .env file with your PostgreSQL credentials!"
        } else {
            Write-Warning ".env.example not found. Please create .env manually"
        }
    }
    
    # Generate secret keys only if Python is available
    if ($script:installationStatus["Python"]) {
        Write-Info "Generating secret keys..."
        try {
            $secretKey = python -c "import secrets; print(secrets.token_urlsafe(32))"
            $jwtSecret = python -c "import secrets; print(secrets.token_urlsafe(32))"
            $encryptionKey = python -c "import secrets; print(secrets.token_urlsafe(32))"
            
            Write-Host ""
            Write-Host "Generated Secret Keys (add to .env):" -ForegroundColor Cyan
            Write-Host "SECRET_KEY=$secretKey" -ForegroundColor White
            Write-Host "JWT_SECRET_KEY=$jwtSecret" -ForegroundColor White
            Write-Host "DATA_ENCRYPTION_KEY=$encryptionKey" -ForegroundColor White
        } catch {
            Write-Warning "Failed to generate secret keys. Generate them manually."
        }
    }
    
    # Add firewall rules
    Write-Info "Adding firewall rules..."
    try {
        New-NetFirewallRule -DisplayName "Dark Web Intel - API" -Direction Inbound -LocalPort 8000 -Protocol TCP -Action Allow -ErrorAction SilentlyContinue | Out-Null
        New-NetFirewallRule -DisplayName "Dark Web Intel - PostgreSQL" -Direction Inbound -LocalPort 5432 -Protocol TCP -Action Allow -ErrorAction SilentlyContinue | Out-Null
        New-NetFirewallRule -DisplayName "Dark Web Intel - Redis" -Direction Inbound -LocalPort 6379 -Protocol TCP -Action Allow -ErrorAction SilentlyContinue | Out-Null
        New-NetFirewallRule -DisplayName "Dark Web Intel - MinIO" -Direction Inbound -LocalPort 9000,9001 -Protocol TCP -Action Allow -ErrorAction SilentlyContinue | Out-Null
        New-NetFirewallRule -DisplayName "Dark Web Intel - Tor" -Direction Inbound -LocalPort 9050,9051 -Protocol TCP -Action Allow -ErrorAction SilentlyContinue | Out-Null
        Write-Success "Firewall rules added"
    } catch {
        Write-Warning "Some firewall rules may already exist or failed to add"
    }
    
    $script:installationStatus["ProjectInit"] = $true
} catch {
    Write-ErrorMsg "Failed to initialize project: $_"
    Write-Warning "Some project initialization steps may need to be done manually"
}

# ============================================
# INSTALLATION COMPLETE
# ============================================
Write-Host ""
Write-Host "============================================" -ForegroundColor Green
Write-Host "Installation Complete!" -ForegroundColor Green
Write-Host "============================================" -ForegroundColor Green
Write-Host ""

Write-Host "Installation Summary:" -ForegroundColor Cyan
if ($script:installationStatus["Winget"]) { Write-Host "  [OK] Windows Package Manager (winget)" -ForegroundColor Green } else { Write-Host "  [FAIL] Windows Package Manager (winget)" -ForegroundColor Red }
if ($script:installationStatus["Python"]) { Write-Host "  [OK] Python 3.12" -ForegroundColor Green } else { Write-Host "  [FAIL] Python 3.12" -ForegroundColor Red }
if ($script:installationStatus["VisualCPP"]) { Write-Host "  [OK] Visual C++ Build Tools" -ForegroundColor Green } else { Write-Host "  [SKIP] Visual C++ Build Tools" -ForegroundColor Yellow }
if ($script:installationStatus["Redis"]) { Write-Host "  [OK] Redis (Memurai)" -ForegroundColor Green } else { Write-Host "  [FAIL] Redis (Memurai)" -ForegroundColor Red }
if ($script:installationStatus["Tor"]) { Write-Host "  [OK] Tor Service" -ForegroundColor Green } else { Write-Host "  [FAIL] Tor Service" -ForegroundColor Red }
if ($script:installationStatus["MinIO"]) { Write-Host "  [OK] MinIO Object Storage" -ForegroundColor Green } else { Write-Host "  [FAIL] MinIO Object Storage" -ForegroundColor Red }
if ($script:installationStatus["Firefox"]) { Write-Host "  [OK] Firefox" -ForegroundColor Green } else { Write-Host "  [FAIL] Firefox" -ForegroundColor Red }
if ($script:installationStatus["Geckodriver"]) { Write-Host "  [OK] Geckodriver" -ForegroundColor Green } else { Write-Host "  [FAIL] Geckodriver" -ForegroundColor Red }
if ($script:installationStatus["Docker"]) { Write-Host "  [OK] Docker Desktop" -ForegroundColor Green } else { Write-Host "  [SKIP] Docker Desktop" -ForegroundColor Yellow }
if ($script:installationStatus["PythonEnv"]) { Write-Host "  [OK] Python Virtual Environment" -ForegroundColor Green } else { Write-Host "  [FAIL] Python Virtual Environment" -ForegroundColor Red }
if ($script:installationStatus["ProjectInit"]) { Write-Host "  [OK] Project Initialization" -ForegroundColor Green } else { Write-Host "  [FAIL] Project Initialization" -ForegroundColor Red }

Write-Host ""
Write-Host "Service Status:" -ForegroundColor Cyan
try {
    $memuraiSvc = Get-Service Memurai -ErrorAction SilentlyContinue
    if ($memuraiSvc) { Get-Service Memurai | Format-Table -Property Name, Status, DisplayName }
} catch { }

try {
    $torSvc = Get-Service Tor -ErrorAction SilentlyContinue
    if ($torSvc) { Get-Service Tor | Format-Table -Property Name, Status, DisplayName }
} catch { }

try {
    $minioSvc = Get-Service MinIO -ErrorAction SilentlyContinue
    if ($minioSvc) { Get-Service MinIO | Format-Table -Property Name, Status, DisplayName }
} catch { }

Write-Host ""
Write-Host "Next Steps:" -ForegroundColor Yellow
Write-Host "1. Edit .env file with your PostgreSQL credentials:" -ForegroundColor White
Write-Host "   DATABASE_URL=postgresql://darkweb_user:YourPassword@localhost:5432/darkweb_intel" -ForegroundColor Gray
Write-Host ""
Write-Host "2. Add the generated secret keys to .env file" -ForegroundColor White
Write-Host ""

if ($script:installationStatus["Python"] -and $script:installationStatus["PythonEnv"]) {
    Write-Host "3. Initialize the database:" -ForegroundColor White
    Write-Host "   python scripts\init_db.py" -ForegroundColor Gray
    Write-Host ""
    Write-Host "4. Download NLP models:" -ForegroundColor White
    Write-Host "   python scripts\download_models.py" -ForegroundColor Gray
    Write-Host ""
    Write-Host "5. Start the application:" -ForegroundColor White
    Write-Host "   docker-compose up -d" -ForegroundColor Gray
    Write-Host "   OR" -ForegroundColor Gray
    Write-Host "   uvicorn backend.main:app --reload" -ForegroundColor Gray
} else {
    Write-Host "3. Install missing components manually (see failed items above)" -ForegroundColor White
    Write-Host ""
    Write-Host "4. Re-run this script to complete installation" -ForegroundColor White
}

Write-Host ""
Write-Host "Failed/Skipped Components:" -ForegroundColor Yellow
$failedComponents = @()
foreach ($component in $script:installationStatus.Keys) {
    if (-not $script:installationStatus[$component]) {
        $failedComponents += $component
    }
}

if ($failedComponents.Count -eq 0) {
    Write-Host "  None - All components installed successfully!" -ForegroundColor Green
} else {
    foreach ($component in $failedComponents) {
        Write-Host "  - $component" -ForegroundColor Red
    }
    Write-Host ""
    Write-Host "Please install failed components manually using INSTALLATION_GUIDE.md" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "Documentation:" -ForegroundColor Yellow
Write-Host "  - INSTALLATION_GUIDE.md - Full installation details" -ForegroundColor White
Write-Host "  - USAGE_GUIDE.md - How to use the system" -ForegroundColor White
Write-Host "  - TROUBLESHOOTING.md - Fix common issues" -ForegroundColor White
Write-Host "  - LEGAL_NOTICE.md - Legal requirements" -ForegroundColor White

Write-Host ""
Write-Host "Installation log saved to: $LOG_FILE" -ForegroundColor Cyan

Stop-Transcript

Write-Host ""
Write-Host "Press any key to exit..." -ForegroundColor Yellow
$null = $Host.UI.RawUI.ReadKey('NoEcho,IncludeKeyDown')
