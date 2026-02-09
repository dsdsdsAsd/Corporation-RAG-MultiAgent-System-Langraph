# 🪟 Удаленное развертывание с Windows на Ubuntu

**Все команды выполняются из PowerShell на Windows!**

---

## 📋 Что вам понадобится

1. **Ubuntu сервер** с SSH доступом
2. **IP адрес** или доменное имя сервера
3. **SSH ключи** или пароль для доступа
4. **PowerShell** на Windows (уже установлен)

---

## 🚀 Быстрое развертывание (одна команда)

### Вариант 1: С паролем

```powershell
# Запустить из PowerShell в папке проекта
.\deploy-to-ubuntu.ps1 -ServerIP "your-server-ip" -Username "ubuntu" -UsePassword
```

### Вариант 2: С SSH ключом (рекомендуется)

```powershell
.\deploy-to-ubuntu.ps1 -ServerIP "your-server-ip" -Username "ubuntu" -SSHKeyPath "C:\Users\YourName\.ssh\id_rsa"
```

---

## 📝 Пошаговая инструкция

### Шаг 1: Настройка SSH доступа (если еще не настроен)

#### Генерация SSH ключа на Windows:

```powershell
# Открыть PowerShell
# Сгенерировать SSH ключ
ssh-keygen -t rsa -b 4096 -C "your_email@example.com"
# Нажать Enter 3 раза (использовать путь по умолчанию, без пароля)

# Скопировать публичный ключ на сервер
type $env:USERPROFILE\.ssh\id_rsa.pub | ssh ubuntu@your-server-ip "mkdir -p ~/.ssh && cat >> ~/.ssh/authorized_keys"
```

#### Или использовать пароль:

```powershell
# Просто используйте флаг -UsePassword при развертывании
# Скрипт попросит ввести пароль
```

### Шаг 2: Настроить .env файл

```powershell
# Отредактировать .env в Windows
notepad .env
```

Заполните:
```bash
OPENAI_API_KEY=sk-your-key-here
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your-anon-key
SUPABASE_SERVICE_KEY=your-service-key
DATABASE_URL=postgresql://postgres:password@db.supabase.co:5432/postgres
SECRET_KEY=your-secret-key-here
```

### Шаг 3: Запустить развертывание

```powershell
# Перейти в папку проекта
cd "C:\Users\10\Desktop\RAG LANGCHAIN"

# Запустить скрипт развертывания
.\deploy-to-ubuntu.ps1 -ServerIP "192.168.1.100" -Username "ubuntu"
```

Скрипт автоматически:
1. ✅ Подключится к серверу
2. ✅ Установит Docker и зависимости
3. ✅ Скопирует проект на сервер
4. ✅ Запустит docker-compose
5. ✅ Проверит статус

---

## 🔧 Управление сервером с Windows

### Просмотр логов

```powershell
# Посмотреть логи backend
.\remote-logs.ps1 -ServerIP "your-server-ip" -Service "backend"

# Посмотреть все логи
.\remote-logs.ps1 -ServerIP "your-server-ip" -Service "all"
```

### Перезапуск сервисов

```powershell
# Перезапустить все
.\remote-control.ps1 -ServerIP "your-server-ip" -Action "restart"

# Остановить
.\remote-control.ps1 -ServerIP "your-server-ip" -Action "stop"

# Запустить
.\remote-control.ps1 -ServerIP "your-server-ip" -Action "start"
```

### Обновление кода

```powershell
# Обновить проект на сервере
.\update-remote.ps1 -ServerIP "your-server-ip"
```

### Проверка статуса

```powershell
# Проверить статус всех сервисов
.\check-status.ps1 -ServerIP "your-server-ip"
```

### Создание бэкапа

```powershell
# Создать бэкап и скачать на Windows
.\remote-backup.ps1 -ServerIP "your-server-ip" -DownloadPath "C:\Backups"
```

---

## 📦 Структура скриптов

После создания у вас будут следующие PowerShell скрипты:

```
RAG LANGCHAIN/
├── deploy-to-ubuntu.ps1      # Главный скрипт развертывания
├── remote-logs.ps1            # Просмотр логов
├── remote-control.ps1         # Управление сервисами
├── update-remote.ps1          # Обновление кода
├── check-status.ps1           # Проверка статуса
├── remote-backup.ps1          # Создание бэкапа
└── ssh-config.ps1             # Настройка SSH
```

---

## 🎯 Примеры использования

### Первое развертывание

```powershell
# 1. Настроить .env
notepad .env

# 2. Развернуть на сервер
.\deploy-to-ubuntu.ps1 -ServerIP "192.168.1.100" -Username "ubuntu"

# 3. Проверить статус
.\check-status.ps1 -ServerIP "192.168.1.100"

# 4. Посмотреть логи
.\remote-logs.ps1 -ServerIP "192.168.1.100" -Service "backend"
```

### Обновление после изменений

```powershell
# Внести изменения в код на Windows
# Затем обновить на сервере:
.\update-remote.ps1 -ServerIP "192.168.1.100"
```

### Ежедневная работа

```powershell
# Проверить статус
.\check-status.ps1 -ServerIP "192.168.1.100"

# Посмотреть логи
.\remote-logs.ps1 -ServerIP "192.168.1.100" -Service "backend" -Lines 100

# Перезапустить при необходимости
.\remote-control.ps1 -ServerIP "192.168.1.100" -Action "restart"
```

---

## 🔐 Безопасность

### Использование SSH ключей (рекомендуется)

```powershell
# Сгенерировать ключ
ssh-keygen -t rsa -b 4096

# Скопировать на сервер
type $env:USERPROFILE\.ssh\id_rsa.pub | ssh ubuntu@server-ip "cat >> ~/.ssh/authorized_keys"

# Использовать в скриптах
.\deploy-to-ubuntu.ps1 -ServerIP "server-ip" -SSHKeyPath "$env:USERPROFILE\.ssh\id_rsa"
```

### Хранение паролей

```powershell
# Создать зашифрованный пароль (один раз)
$password = Read-Host "Enter password" -AsSecureString
$password | ConvertFrom-SecureString | Out-File "$env:USERPROFILE\.ssh\server-password.txt"

# Скрипты будут автоматически использовать этот файл
```

---

## ⚠️ Troubleshooting

### Проблема: "Permission denied"

```powershell
# Проверить SSH подключение
ssh ubuntu@your-server-ip

# Если не работает, добавить ключ:
ssh-copy-id ubuntu@your-server-ip
```

### Проблема: "Connection timeout"

```powershell
# Проверить доступность сервера
Test-Connection -ComputerName your-server-ip -Count 4

# Проверить открыт ли порт SSH
Test-NetConnection -ComputerName your-server-ip -Port 22
```

### Проблема: "Docker not found"

```powershell
# Скрипт автоматически установит Docker
# Или установите вручную:
.\deploy-to-ubuntu.ps1 -ServerIP "server-ip" -InstallDocker
```

---

## 📊 Мониторинг с Windows

### Создать dashboard в PowerShell

```powershell
# Запустить мониторинг (обновляется каждые 5 секунд)
.\monitor-dashboard.ps1 -ServerIP "your-server-ip"
```

Покажет:
- ✅ Статус сервисов
- 📊 Использование CPU/RAM
- 📝 Последние логи
- 🌐 Доступность API

---

## 🎉 Готово!

Теперь вы можете полностью управлять Ubuntu сервером с Windows, не заходя в Linux терминал!

**Следующие шаги:**
1. Запустите `.\deploy-to-ubuntu.ps1`
2. Дождитесь завершения установки
3. Проверьте статус через `.\check-status.ps1`
4. Откройте http://your-server-ip в браузере

---

**Нужна помощь?** Все скрипты имеют встроенную справку:
```powershell
Get-Help .\deploy-to-ubuntu.ps1 -Detailed
```
