<#
.SYNOPSIS
    Проверка статуса системы на удаленном сервере

.PARAMETER ServerIP
    IP адрес сервера

.PARAMETER Username
    Имя пользователя

.EXAMPLE
    .\check-status.ps1 -ServerIP "192.168.1.100"
#>

param(
    [Parameter(Mandatory=$true)]
    [string]$ServerIP,
    
    [Parameter(Mandatory=$false)]
    [string]$Username = "ubuntu",
    
    [Parameter(Mandatory=$false)]
    [string]$ProjectPath = "~/RAG-LANGCHAIN"
)

Write-Host @"

╔══════════════════════════════════════════════════════════╗
║   Проверка статуса RAG системы                          ║
║   Сервер: $ServerIP
╚══════════════════════════════════════════════════════════╝

"@ -ForegroundColor Cyan

# 1. Статус контейнеров
Write-Host "📦 Статус Docker контейнеров:" -ForegroundColor Yellow
ssh "$Username@$ServerIP" "cd $ProjectPath && docker compose ps"

Write-Host "`n"

# 2. Health check
Write-Host "🏥 Health Check:" -ForegroundColor Yellow
$health = ssh "$Username@$ServerIP" "curl -s http://localhost:8000/health 2>/dev/null"
if ($health) {
    Write-Host $health -ForegroundColor Green
} else {
    Write-Host "❌ Health check failed" -ForegroundColor Red
}

Write-Host "`n"

# 3. Использование ресурсов
Write-Host "💻 Использование ресурсов:" -ForegroundColor Yellow
ssh "$Username@$ServerIP" "docker stats --no-stream --format 'table {{.Name}}\t{{.CPUPerc}}\t{{.MemUsage}}'"

Write-Host "`n"

# 4. Доступность портов
Write-Host "🌐 Доступность портов:" -ForegroundColor Yellow
$ports = @(8000, 80, 443)
foreach ($port in $ports) {
    $result = Test-NetConnection -ComputerName $ServerIP -Port $port -WarningAction SilentlyContinue
    if ($result.TcpTestSucceeded) {
        Write-Host "  ✅ Порт $port открыт" -ForegroundColor Green
    } else {
        Write-Host "  ❌ Порт $port закрыт" -ForegroundColor Red
    }
}

Write-Host "`n"

# 5. Последние логи
Write-Host "📝 Последние логи (5 строк):" -ForegroundColor Yellow
ssh "$Username@$ServerIP" "cd $ProjectPath && docker compose logs --tail=5 backend"

Write-Host "`n✅ Проверка завершена" -ForegroundColor Green
