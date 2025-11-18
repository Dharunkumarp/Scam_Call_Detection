# Setup Script for Scam Detection
# This script will help you configure the Gemini API key

Write-Host "`n🛡️  SCAM DETECTION SETUP`n" -ForegroundColor Cyan
Write-Host "This script will configure your Google Gemini API key for scam detection.`n"

# Check if API key is already set
$existingKey = [System.Environment]::GetEnvironmentVariable('GEMINI_API_KEY', 'User')

if ($existingKey) {
    Write-Host "✅ API key is already configured!" -ForegroundColor Green
    Write-Host "Current key: $($existingKey.Substring(0, [Math]::Min(10, $existingKey.Length)))..." -ForegroundColor Yellow
    Write-Host ""
    $overwrite = Read-Host "Do you want to update it? (y/n)"
    if ($overwrite -ne 'y') {
        Write-Host "`n✅ Keeping existing API key. You're all set!" -ForegroundColor Green
        exit
    }
}

Write-Host "`n📝 Instructions:" -ForegroundColor Yellow
Write-Host "1. Visit: https://makersuite.google.com/app/apikey"
Write-Host "2. Sign in with your Google account"
Write-Host "3. Click 'Create API Key'"
Write-Host "4. Copy the API key`n"

$apiKey = Read-Host "Enter your Gemini API Key"

if ([string]::IsNullOrWhiteSpace($apiKey)) {
    Write-Host "`n❌ No API key provided. Exiting." -ForegroundColor Red
    exit
}

# Set the environment variable permanently
try {
    [System.Environment]::SetEnvironmentVariable('GEMINI_API_KEY', $apiKey, 'User')
    
    # Also set for current session
    $env:GEMINI_API_KEY = $apiKey
    
    Write-Host "`n✅ API key configured successfully!" -ForegroundColor Green
    Write-Host "✅ Environment variable set for current and future sessions" -ForegroundColor Green
    
    Write-Host "`n📦 Installing dependencies..." -ForegroundColor Cyan
    pip install -r requirements.txt
    
    Write-Host "`n🚀 Setup complete!" -ForegroundColor Green
    Write-Host "`nYou can now run the application with:" -ForegroundColor Yellow
    Write-Host "    python app.py`n" -ForegroundColor Cyan
    
} catch {
    Write-Host "`n❌ Error setting environment variable: $_" -ForegroundColor Red
    Write-Host "`nYou can set it manually with:" -ForegroundColor Yellow
    Write-Host "    `$env:GEMINI_API_KEY=`"$apiKey`"`n" -ForegroundColor Cyan
}
