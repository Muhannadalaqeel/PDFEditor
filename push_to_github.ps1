# Script to push PDF Editor project to GitHub
# Usage: .\push_to_github.ps1 -GitHubUsername "your_username" -RepoName "pdf-section-remover"

param(
    [Parameter(Mandatory=$true)]
    [string]$GitHubUsername,
    
    [Parameter(Mandatory=$true)]
    [string]$RepoName
)

$repoPath = "$env:TEMP\PDFEditor_Git"

Write-Host "🚀 Preparing to push to GitHub..." -ForegroundColor Green
Write-Host "Repository: https://github.com/$GitHubUsername/$RepoName" -ForegroundColor Cyan

# Check if repository exists locally
if (-not (Test-Path $repoPath)) {
    Write-Host "❌ Repository not found at $repoPath" -ForegroundColor Red
    exit 1
}

Set-Location $repoPath

# Remove existing remote if any
git remote remove origin 2>$null

# Add remote
Write-Host "📡 Adding remote repository..." -ForegroundColor Yellow
git remote add origin "https://github.com/$GitHubUsername/$RepoName.git"

if ($LASTEXITCODE -ne 0) {
    Write-Host "❌ Failed to add remote. Make sure the repository exists on GitHub." -ForegroundColor Red
    Write-Host "💡 Create it at: https://github.com/new" -ForegroundColor Yellow
    exit 1
}

# Set branch to main
git branch -M main

# Push to GitHub
Write-Host "⬆️  Pushing to GitHub..." -ForegroundColor Yellow
git push -u origin main

if ($LASTEXITCODE -eq 0) {
    Write-Host "✅ Successfully pushed to GitHub!" -ForegroundColor Green
    Write-Host "🔗 Repository URL: https://github.com/$GitHubUsername/$RepoName" -ForegroundColor Cyan
    
    # Optionally copy .git folder back to original location
    $copyBack = Read-Host "Copy .git folder back to original project? (y/n)"
    if ($copyBack -eq "y" -or $copyBack -eq "Y") {
        $originalPath = "c:\Users\alaqe\OneDrive\Desktop\PDFEditor"
        Copy-Item "$repoPath\.git" "$originalPath\" -Recurse -Force -ErrorAction SilentlyContinue
        if ($?) {
            Write-Host "✅ Copied .git folder to original project" -ForegroundColor Green
        } else {
            Write-Host "⚠️  Could not copy .git folder (may need to close Cursor/VS Code)" -ForegroundColor Yellow
        }
    }
} else {
    Write-Host "❌ Failed to push. Check your GitHub credentials." -ForegroundColor Red
    Write-Host "💡 You may need to authenticate. Use Personal Access Token instead of password." -ForegroundColor Yellow
}

Set-Location $PSScriptRoot
