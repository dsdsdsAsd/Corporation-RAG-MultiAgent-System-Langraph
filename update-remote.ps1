<#
.SYNOPSIS
    Обновление кода на удаленном сервере

.PARAMETER ServerIP
    IP адрес сервера

.PARAMETER Username
    Имя пользователя

.PARAMETER Rebuild
    Пересобрать Docker образы

.EXAMPLE
    .\update-remote.ps1 -ServerIP "192.168.1.100"

.EXAMPLE
    .\update-remote.ps1 -ServerIP "192.168.1.100" -Rebuild
#>

param(
    [Parameter(Mandatory=$true)]
    [string]$ServerIP,
    
    [Parameter(Mandatory=$false)]
    [string]$Username = "ubuntu",
    
    [Parameter(Mandatory=$false)]
    [switch]$Rebuild,
    
    [Parameter(Mandatory=$false)]
    [string]$ProjectPath = "~/RAG-LANGCHAIN"
)

Write-Host "🔄 Обновление проекта на сервере..." -ForegroundColor Cyan

# 1. Копирование обновленных файлов
Write-Host "`n📦 Копирование файлов..." -ForegroundColor Yellow

$filesToCopy = @(
    "backend",
    "frontend",
    "requirements.txt",
    ".env"
)

foreach ($file in $filesToCopy) {
    if (Test-Path $file) {
        Write-Host "  → Копирование $file..." -ForegroundColor Gray
        scp -r $file "$Username@${ServerIP}:$ProjectPath/"
    }
}

Write-Host "✅ Файлы скопированы" -ForegroundColor Green

# 2. Перезапуск контейнеров
Write-Host "`n🔄 Перезапуск контейнеров..." -ForegroundColor Yellow

if ($Rebuild) {
    Write-Host "  → Пересборка образов..." -ForegroundColor Gray
    ssh "$Username@$ServerIP" "cd $ProjectPath && docker compose build --no-cache"
}

ssh "$Username@$ServerIP" "cd $ProjectPath && docker compose up -d --force-recreate"

Write-Host "✅ Контейнеры перезапущены" -ForegroundColor Green

# 3. Проверка статуса
Write-Host "`n📊 Проверка статуса..." -ForegroundColor Yellow
Start-Sleep -Seconds 5

ssh "$Username@$ServerIP" "cd $ProjectPath && docker compose ps"

Write-Host "`n✅ Обновление завершено!" -ForegroundColor Green
Write-Host "🌐 Проверьте: http://$ServerIP:8000" -ForegroundColor Cyan
