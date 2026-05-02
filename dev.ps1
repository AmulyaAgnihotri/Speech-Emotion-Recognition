<#
# Development helper script for PowerShell

param(
    [string]$Command = ""
)

function Show-Help {
    Write-Host "Usage: .\dev.ps1 [command]"
    Write-Host ""
    Write-Host "Commands:"
    Write-Host "  .\dev.ps1 setup      - Install all dependencies"
    Write-Host "  .\dev.ps1 frontend   - Start frontend dev server"
    Write-Host "  .\dev.ps1 backend    - Start backend server"
    Write-Host "  .\dev.ps1 clean      - Clean build artifacts"
    Write-Host "  .\dev.ps1 build      - Build both frontend and backend"
    Write-Host "  .\dev.ps1 help       - Show this help message"
    Write-Host ""
}

function Setup-Dependencies {
    Write-Host "Installing frontend dependencies..." -ForegroundColor Cyan
    Push-Location app
    npm install
    Pop-Location
    
    Write-Host ""
    Write-Host "Installing backend dependencies..." -ForegroundColor Cyan
    Push-Location backend
    pip install -r requirements.txt
    Pop-Location
    
    Write-Host ""
    Write-Host "✓ Setup complete!" -ForegroundColor Green
}

function Start-Frontend {
    Write-Host "Starting frontend dev server..." -ForegroundColor Cyan
    Push-Location app
    npm run dev
    Pop-Location
}

function Start-Backend {
    Write-Host "Starting backend server..." -ForegroundColor Cyan
    Push-Location backend
    python app.py
    Pop-Location
}

function Clean-Build {
    Write-Host "Cleaning build artifacts..." -ForegroundColor Cyan
    
    $paths = @(
        "app\dist",
        "app\.vite",
        "backend\__pycache__",
        "app\node_modules\.vite"
    )
    
    foreach ($path in $paths) {
        if (Test-Path $path) {
            Remove-Item $path -Recurse -Force -ErrorAction SilentlyContinue
            Write-Host "  ✓ Removed $path"
        }
    }
    
    Write-Host "✓ Clean complete!" -ForegroundColor Green
}

function Build-Project {
    Write-Host "Building frontend..." -ForegroundColor Cyan
    Push-Location app
    npm run build
    Pop-Location
    
    Write-Host ""
    Write-Host "✓ Build complete!" -ForegroundColor Green
}

# Main script logic
switch ($Command.ToLower()) {
    "setup" { Setup-Dependencies }
    "frontend" { Start-Frontend }
    "backend" { Start-Backend }
    "clean" { Clean-Build }
    "build" { Build-Project }
    "help" { Show-Help }
    "" { Show-Help }
    default {
        Write-Host "Unknown command: $Command" -ForegroundColor Red
        Show-Help
        exit 1
    }
}
#>
