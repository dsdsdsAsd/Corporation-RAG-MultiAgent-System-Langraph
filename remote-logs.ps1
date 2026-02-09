<#
.SYNOPSIS
    Просмотр логов с удаленного сервера

.PARAMETER ServerIP
    IP адрес сервера

.PARAMETER Username
    Имя пользователя (по умолчанию: ubuntu)

.PARAMETER Service
    Сервис для просмотра логов: backend, redis, nginx, all

.PARAMETER Lines
    Количество строк для отображения (по умолчанию: 50)

.PARAMETER Follow
    Следить за логами в реальном времени

.EXAMPLE
    .\remote-logs.ps1 -ServerIP "192.168.1.100" -Service "backend"

.EXAMPLE
    .\remote-logs.ps1 -ServerIP "192.168.1.100" -Service "all" -Lines 100

.EXAMPLE
    .\remote-logs.ps1 -ServerIP "192.168.1.100" -Service "backend" -Follow
#>

param(
    [Parameter(Mandatory=$true)]
    [string]$ServerIP,
    
    [Parameter(Mandatory=$false)]
    [string]$Username = "ubuntu",
    
    [Parameter(Mandatory=$false)]
    [ValidateSet("backend", "redis", "nginx", "all")]
    [string]$Service = "backend",
    
    [Parameter(Mandatory=$false)]
    [int]$Lines = 50,
    
    [Parameter(Mandatory=$false)]
    [switch]$Follow,
    
    [Parameter(Mandatory=$false)]
    [string]$ProjectPath = "~/RAG-LANGCHAIN"
)

Write-Host "📝 Получение логов с $ServerIP..." -ForegroundColor Cyan

$followFlag = if ($Follow) { "-f" } else { "" }

if ($Service -eq "all") {
    $command = "cd $ProjectPath && docker compose logs $followFlag --tail=$Lines"
} else {
    $command = "cd $ProjectPath && docker compose logs $followFlag --tail=$Lines $Service"
}

Write-Host "Команда: $command" -ForegroundColor Gray
Write-Host ""

ssh "$Username@$ServerIP" $command
