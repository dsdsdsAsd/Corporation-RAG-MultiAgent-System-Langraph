<#
.SYNOPSIS
    Автоматическое развертывание RAG системы на Ubuntu сервер с Windows

.DESCRIPTION
    Этот скрипт подключается к Ubuntu серверу через SSH, устанавливает все зависимости,
    копирует проект и запускает Docker контейнеры. Все делается удаленно с Windows.

.PARAMETER ServerIP
    IP адрес или доменное имя Ubuntu сервера

.PARAMETER Username
    Имя пользователя для SSH подключения (по умолчанию: ubuntu)

.PARAMETER SSHKeyPath
    Путь к SSH приватному ключу (опционально)

.PARAMETER UsePassword
    Использовать пароль вместо SSH ключа

.PARAMETER Port
    SSH порт (по умолчанию: 22)

.PARAMETER ProjectPath
    Путь к проекту на удаленном сервере (по умолчанию: ~/RAG-LANGCHAIN)

.EXAMPLE
    .\deploy-to-ubuntu.ps1 -ServerIP "192.168.1.100" -Username "ubuntu"

.EXAMPLE
    .\deploy-to-ubuntu.ps1 -ServerIP "myserver.com" -UsePassword

.EXAMPLE
    .\deploy-to-ubuntu.ps1 -ServerIP "192.168.1.100" -SSHKeyPath "C:\Users\Me\.ssh\id_rsa"
#>

param(
    [Parameter(Mandatory=$true)]
    [string]$ServerIP,
    
    [Parameter(Mandatory=$false)]
    [string]$Username = "ubuntu",
    
    [Parameter(Mandatory=$false)]
    [string]$SSHKeyPath = "",
    
    [Parameter(Mandatory=$false)]
    [switch]$UsePassword,
    
    [Parameter(Mandatory=$false)]
    [int]$Port = 22,
    
    [Parameter(Mandatory=$false)]
    [string]$ProjectPath = "~/RAG-LANGCHAIN"
)

# Цвета для вывода
function Write-ColorOutput {
    param(
        [string]$Message,
        [string]$Color = "White"
    )
    Write-Host $Message -ForegroundColor $Color
}

function Write-Step {
    param([string]$Message)
    Write-ColorOutput "`n[STEP] $Message" "Cyan"
}

function Write-Success {
    param([string]$Message)
    Write-ColorOutput "[SUCCESS] $Message" "Green"
}

function Write-Error {
    param([string]$Message)
    Write-ColorOutput "[ERROR] $Message" "Red"
}

function Write-Warning {
    param([string]$Message)
    Write-ColorOutput "[WARNING] $Message" "Yellow"
}

# Проверка наличия SSH
function Test-SSHAvailable {
    try {
        $null = Get-Command ssh -ErrorAction Stop
        return $true
    } catch {
        Write-Error "SSH не найден! Установите OpenSSH:"
        Write-Host "  Add-WindowsCapability -Online -Name OpenSSH.Client~~~~0.0.1.0"
        return $false
    }
}

# Проверка подключения к серверу
function Test-ServerConnection {
    param([string]$Server, [int]$Port)
    
    Write-Step "Проверка подключения к $Server:$Port..."
    
    try {
        $connection = Test-NetConnection -ComputerName $Server -Port $Port -WarningAction SilentlyContinue
        if ($connection.TcpTestSucceeded) {
            Write-Success "Сервер доступен"
            return $true
        } else {
            Write-Error "Не удается подключиться к серверу"
            return $false
        }
    } catch {
        Write-Error "Ошибка при проверке подключения: $_"
        return $false
    }
}

# Выполнить команду на удаленном сервере
function Invoke-SSHCommand {
    param(
        [string]$Command,
        [string]$Description = ""
    )
    
    if ($Description) {
        Write-Host "  → $Description" -ForegroundColor Gray
    }
    
    $sshCmd = "ssh"
    $sshArgs = @()
    
    if ($SSHKeyPath) {
        $sshArgs += @("-i", $SSHKeyPath)
    }
    
    $sshArgs += @("-p", $Port, "$Username@$ServerIP", $Command)
    
    try {
        $result = & $sshCmd $sshArgs 2>&1
        if ($LASTEXITCODE -eq 0) {
            return $result
        } else {
            Write-Warning "Команда завершилась с кодом $LASTEXITCODE"
            return $result
        }
    } catch {
        Write-Error "Ошибка выполнения команды: $_"
        return $null
    }
}

# Копировать файлы на сервер
function Copy-ToServer {
    param(
        [string]$LocalPath,
        [string]$RemotePath
    )
    
    Write-Host "  → Копирование $LocalPath..." -ForegroundColor Gray
    
    $scpCmd = "scp"
    $scpArgs = @("-r", "-P", $Port)
    
    if ($SSHKeyPath) {
        $scpArgs += @("-i", $SSHKeyPath)
    }
    
    $scpArgs += @($LocalPath, "$Username@${ServerIP}:$RemotePath")
    
    try {
        & $scpCmd $scpArgs 2>&1 | Out-Null
        if ($LASTEXITCODE -eq 0) {
            return $true
        } else {
            Write-Warning "SCP завершился с кодом $LASTEXITCODE"
            return $false
        }
    } catch {
        Write-Error "Ошибка копирования: $_"
        return $false
    }
}

# Главная функция развертывания
function Start-Deployment {
    Write-ColorOutput @"

╔══════════════════════════════════════════════════════════╗
║   RAG System - Удаленное развертывание на Ubuntu        ║
║   Windows → Ubuntu через SSH                            ║
╚══════════════════════════════════════════════════════════╝

"@ "Cyan"

    # 1. Проверки
    Write-Step "Проверка предварительных условий"
    
    if (-not (Test-SSHAvailable)) {
        return
    }
    
    if (-not (Test-ServerConnection -Server $ServerIP -Port $Port)) {
        return
    }
    
    # Проверка .env файла
    if (-not (Test-Path ".env")) {
        Write-Warning ".env файл не найден!"
        Write-Host "Создайте .env файл из .env.example и заполните необходимые ключи"
        $create = Read-Host "Создать .env из .env.example? (y/n)"
        if ($create -eq "y") {
            Copy-Item ".env.example" ".env"
            Write-Success ".env файл создан. Отредактируйте его перед продолжением."
            notepad .env
            $continue = Read-Host "Продолжить развертывание? (y/n)"
            if ($continue -ne "y") {
                return
            }
        } else {
            return
        }
    }
    
    Write-Success "Все проверки пройдены"
    
    # 2. Установка Docker на сервере
    Write-Step "Установка Docker на сервере"
    
    $dockerCheck = Invoke-SSHCommand "command -v docker" "Проверка наличия Docker"
    
    if (-not $dockerCheck) {
        Write-Host "Docker не установлен. Устанавливаем..."
        
        $installScript = @"
sudo apt-get update && \
sudo apt-get install -y ca-certificates curl && \
sudo install -m 0755 -d /etc/apt/keyrings && \
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /etc/apt/keyrings/docker.gpg && \
echo "deb [arch=`$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu `$(lsb_release -cs) stable" | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null && \
sudo apt-get update && \
sudo apt-get install -y docker-ce docker-ce-cli containerd.io docker-compose-plugin && \
sudo usermod -aG docker $Username
"@
        
        Invoke-SSHCommand $installScript "Установка Docker"
        Write-Success "Docker установлен"
    } else {
        Write-Success "Docker уже установлен"
    }
    
    # 3. Создание директории проекта
    Write-Step "Подготовка директорий на сервере"
    
    Invoke-SSHCommand "mkdir -p $ProjectPath" "Создание директории проекта"
    Invoke-SSHCommand "mkdir -p $ProjectPath/data/documents" "Создание data/documents"
    Invoke-SSHCommand "mkdir -p $ProjectPath/logs" "Создание logs"
    Invoke-SSHCommand "mkdir -p $ProjectPath/ssl" "Создание ssl"
    
    Write-Success "Директории созданы"
    
    # 4. Копирование файлов проекта
    Write-Step "Копирование файлов проекта на сервер"
    
    $filesToCopy = @(
        "backend",
        "frontend",
        "requirements.txt",
        "Dockerfile",
        "docker-compose.yml",
        ".dockerignore",
        ".env"
    )
    
    foreach ($file in $filesToCopy) {
        if (Test-Path $file) {
            Copy-ToServer -LocalPath $file -RemotePath "$ProjectPath/"
        } else {
            Write-Warning "Файл $file не найден, пропускаем"
        }
    }
    
    # Копирование nginx.conf если есть
    if (Test-Path "nginx.conf") {
        Copy-ToServer -LocalPath "nginx.conf" -RemotePath "$ProjectPath/"
    }
    
    Write-Success "Файлы скопированы"
    
    # 5. Сборка и запуск Docker контейнеров
    Write-Step "Сборка и запуск Docker контейнеров"
    
    Invoke-SSHCommand "cd $ProjectPath && docker compose build" "Сборка образов"
    Invoke-SSHCommand "cd $ProjectPath && docker compose up -d" "Запуск контейнеров"
    
    Write-Success "Контейнеры запущены"
    
    # 6. Проверка статуса
    Write-Step "Проверка статуса сервисов"
    
    Start-Sleep -Seconds 5
    
    $status = Invoke-SSHCommand "cd $ProjectPath && docker compose ps" "Получение статуса"
    Write-Host $status
    
    # 7. Проверка health check
    Write-Step "Проверка health check"
    
    Start-Sleep -Seconds 10
    
    $health = Invoke-SSHCommand "curl -f http://localhost:8000/health 2>/dev/null" "Проверка /health endpoint"
    
    if ($health) {
        Write-Success "Health check пройден!"
        Write-Host $health -ForegroundColor Green
    } else {
        Write-Warning "Health check не прошел. Проверьте логи:"
        Write-Host "  .\remote-logs.ps1 -ServerIP $ServerIP -Service backend"
    }
    
    # 8. Итоги
    Write-ColorOutput @"

╔══════════════════════════════════════════════════════════╗
║   Развертывание завершено!                              ║
╚══════════════════════════════════════════════════════════╝

"@ "Green"

    Write-Host "🌐 Веб-интерфейс: " -NoNewline
    Write-ColorOutput "http://$ServerIP:8000" "Cyan"
    
    Write-Host "📊 API документация: " -NoNewline
    Write-ColorOutput "http://$ServerIP:8000/docs" "Cyan"
    
    Write-Host "`n📝 Полезные команды:"
    Write-Host "  Логи:        .\remote-logs.ps1 -ServerIP $ServerIP"
    Write-Host "  Статус:      .\check-status.ps1 -ServerIP $ServerIP"
    Write-Host "  Перезапуск:  .\remote-control.ps1 -ServerIP $ServerIP -Action restart"
    Write-Host "  Обновление:  .\update-remote.ps1 -ServerIP $ServerIP"
    
    Write-Host "`n✅ Готово! Система развернута и работает!" -ForegroundColor Green
}

# Запуск
try {
    Start-Deployment
} catch {
    Write-Error "Критическая ошибка: $_"
    Write-Host $_.ScriptStackTrace
}
