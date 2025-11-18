# Run this script as Administrator to allow Flask server through Windows Firewall

Write-Host "🔥 Adding Windows Firewall Rule for Flask Server..." -ForegroundColor Cyan

# Add firewall rule for port 5000
netsh advfirewall firewall add rule name="Flask Voice Call Server" dir=in action=allow protocol=TCP localport=5000

Write-Host "✅ Firewall rule added successfully!" -ForegroundColor Green
Write-Host ""
Write-Host "Your server should now be accessible from other devices on the network." -ForegroundColor Yellow
Write-Host "Other laptops can access: http://10.55.163.250:5000" -ForegroundColor White
Write-Host ""
Write-Host "Press any key to exit..."
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
