<#
.SYNOPSIS
    Управление сервисами на удаленном сервере

.PARAMETER ServerIP
    IP адрес сервера

.PARAMETER Username
    Имя пользователя

.PARAMETER Action
    Действие: start, stop, restart, status

.EXAMPLE
    .\remote-control.ps1 -ServerIP "192.168.1.100" -Action "restart"

.EXAMPLE
    .\remote-control.ps1 -ServerIP "192.168.1.100" -Action "status"
#>

param(
    [Parameter(Mandatory=$true)]
    [string]$ServerIP,
    
    [Parameter(Mandatory=$false)]
    [string]$Username = "ubuntu",
    
    [Parameter(Mandatory=$true)]
    [ValidateSet("start", "stop", "restart", "status")]
    [string]$Action,
    
    [Parameter(Mandatory=$false)]
    [string]$ProjectPath = "~/RAG-LANGCHAIN"
)

Write-Host "🎮 Управление сервисами: $Action" -ForegroundColor Cyan

switch ($Action) {
    "start" {
        Write-Host "▶️  Запуск сервисов..." -ForegroundColor Green
        ssh "$Username@$ServerIP" "cd $ProjectPath && docker compose up -d"
    }
    "stop" {
        Write-Host "⏹️  Остановка сервисов..." -ForegroundColor Yellow
        ssh "$Username@$ServerIP" "cd $ProjectPath && docker compose down"
    }
    "restart" {
        Write-Host "🔄 Перезапуск сервисов..." -ForegroundColor Cyan
        ssh "$Username@$ServerIP" "cd $ProjectPath && docker compose restart"
    }
    "status" {
        Write-Host "📊 Статус сервисов:" -ForegroundColor Cyan
        ssh "$Username@$ServerIP" "cd $ProjectPath && docker compose ps"
    }
}

Write-Host "`n✅ Готово!" -ForegroundColor Green
