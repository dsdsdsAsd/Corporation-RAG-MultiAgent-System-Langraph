# 🪟 Развертывание с Windows на Ubuntu - Быстрый старт

## ✨ Одна команда для развертывания!

```powershell
.\deploy-to-ubuntu.ps1 -ServerIP "your-server-ip" -Username "ubuntu"
```

---

## 📋 Что нужно перед началом

### На Windows:
- ✅ PowerShell (уже установлен)
- ✅ SSH клиент (встроен в Windows 10/11)
- ✅ Проект RAG LANGCHAIN

### На Ubuntu сервере:
- ✅ Ubuntu 22.04+ с SSH доступом
- ✅ Минимум 4GB RAM
- ✅ Открытый порт 22 (SSH)

---

## 🚀 Пошаговая инструкция

### Шаг 1: Настройка SSH (один раз)

#### Вариант А: Генерация SSH ключа (рекомендуется)

```powershell
# В PowerShell на Windows
ssh-keygen -t rsa -b 4096

# Скопировать ключ на сервер
type $env:USERPROFILE\.ssh\id_rsa.pub | ssh ubuntu@your-server-ip "mkdir -p ~/.ssh && cat >> ~/.ssh/authorized_keys"

# Проверить подключение
ssh ubuntu@your-server-ip
```

#### Вариант Б: Использование пароля

```powershell
# Просто используйте флаг -UsePassword
.\deploy-to-ubuntu.ps1 -ServerIP "your-server-ip" -UsePassword
# Скрипт попросит ввести пароль
```

### Шаг 2: Настройка .env файла

```powershell
# Открыть .env в блокноте
notepad .env
```

Заполните обязательные поля:
```bash
OPENAI_API_KEY=sk-ваш-ключ-здесь
SUPABASE_URL=https://ваш-проект.supabase.co
SUPABASE_KEY=ваш-anon-ключ
SUPABASE_SERVICE_KEY=ваш-service-ключ
DATABASE_URL=postgresql://postgres:пароль@db.supabase.co:5432/postgres
```

### Шаг 3: Запуск развертывания

```powershell
# Перейти в папку проекта
cd "C:\Users\10\Desktop\RAG LANGCHAIN"

# Запустить развертывание
.\deploy-to-ubuntu.ps1 -ServerIP "192.168.1.100" -Username "ubuntu"
```

Скрипт автоматически:
1. ✅ Проверит подключение к серверу
2. ✅ Установит Docker на Ubuntu
3. ✅ Скопирует все файлы проекта
4. ✅ Соберет Docker образы
5. ✅ Запустит контейнеры
6. ✅ Проверит работоспособность

**Время выполнения:** 5-10 минут

### Шаг 4: Проверка

```powershell
# Проверить статус
.\check-status.ps1 -ServerIP "192.168.1.100"

# Открыть в браузере
start http://192.168.1.100:8000
```

---

## 🎮 Управление сервером с Windows

### Просмотр логов

```powershell
# Логи backend
.\remote-logs.ps1 -ServerIP "192.168.1.100" -Service "backend"

# Все логи
.\remote-logs.ps1 -ServerIP "192.168.1.100" -Service "all"

# Следить за логами в реальном времени
.\remote-logs.ps1 -ServerIP "192.168.1.100" -Service "backend" -Follow

# Последние 100 строк
.\remote-logs.ps1 -ServerIP "192.168.1.100" -Service "backend" -Lines 100
```

### Управление сервисами

```powershell
# Перезапустить
.\remote-control.ps1 -ServerIP "192.168.1.100" -Action "restart"

# Остановить
.\remote-control.ps1 -ServerIP "192.168.1.100" -Action "stop"

# Запустить
.\remote-control.ps1 -ServerIP "192.168.1.100" -Action "start"

# Статус
.\remote-control.ps1 -ServerIP "192.168.1.100" -Action "status"
```

### Обновление кода

```powershell
# Обновить код (без пересборки)
.\update-remote.ps1 -ServerIP "192.168.1.100"

# Обновить с пересборкой образов
.\update-remote.ps1 -ServerIP "192.168.1.100" -Rebuild
```

### Проверка статуса

```powershell
# Полная проверка системы
.\check-status.ps1 -ServerIP "192.168.1.100"
```

Покажет:
- 📦 Статус контейнеров
- 🏥 Health check
- 💻 Использование ресурсов
- 🌐 Доступность портов
- 📝 Последние логи

---

## 📝 Примеры использования

### Первое развертывание

```powershell
# 1. Настроить .env
notepad .env

# 2. Развернуть
.\deploy-to-ubuntu.ps1 -ServerIP "192.168.1.100" -Username "ubuntu"

# 3. Проверить
.\check-status.ps1 -ServerIP "192.168.1.100"

# 4. Открыть в браузере
start http://192.168.1.100:8000
```

### Ежедневная работа

```powershell
# Утром: проверить статус
.\check-status.ps1 -ServerIP "192.168.1.100"

# Посмотреть логи
.\remote-logs.ps1 -ServerIP "192.168.1.100" -Service "backend" -Lines 50

# Если нужно перезапустить
.\remote-control.ps1 -ServerIP "192.168.1.100" -Action "restart"
```

### После изменений в коде

```powershell
# 1. Внести изменения в Windows
# 2. Обновить на сервере
.\update-remote.ps1 -ServerIP "192.168.1.100"

# 3. Проверить логи
.\remote-logs.ps1 -ServerIP "192.168.1.100" -Service "backend" -Lines 20
```

---

## ⚙️ Параметры скриптов

### deploy-to-ubuntu.ps1

```powershell
-ServerIP "192.168.1.100"           # IP адрес сервера (обязательно)
-Username "ubuntu"                   # Имя пользователя (по умолчанию: ubuntu)
-SSHKeyPath "C:\Users\Me\.ssh\id_rsa"  # Путь к SSH ключу (опционально)
-UsePassword                         # Использовать пароль вместо ключа
-Port 22                            # SSH порт (по умолчанию: 22)
-ProjectPath "~/RAG-LANGCHAIN"      # Путь на сервере
```

### Примеры:

```powershell
# С SSH ключом
.\deploy-to-ubuntu.ps1 -ServerIP "192.168.1.100"

# С паролем
.\deploy-to-ubuntu.ps1 -ServerIP "192.168.1.100" -UsePassword

# Другой порт SSH
.\deploy-to-ubuntu.ps1 -ServerIP "192.168.1.100" -Port 2222

# Другой пользователь
.\deploy-to-ubuntu.ps1 -ServerIP "192.168.1.100" -Username "myuser"
```

---

## 🔧 Troubleshooting

### Проблема: "SSH не найден"

```powershell
# Установить OpenSSH на Windows
Add-WindowsCapability -Online -Name OpenSSH.Client~~~~0.0.1.0
```

### Проблема: "Permission denied"

```powershell
# Проверить SSH подключение
ssh ubuntu@your-server-ip

# Если не работает, скопировать ключ заново
ssh-copy-id ubuntu@your-server-ip
```

### Проблема: "Connection timeout"

```powershell
# Проверить доступность сервера
Test-Connection -ComputerName your-server-ip

# Проверить порт SSH
Test-NetConnection -ComputerName your-server-ip -Port 22
```

### Проблема: "Docker не запускается"

```powershell
# Посмотреть логи
.\remote-logs.ps1 -ServerIP "your-server-ip" -Service "backend"

# Перезапустить
.\remote-control.ps1 -ServerIP "your-server-ip" -Action "restart"
```

---

## 📚 Дополнительная документация

- **Полное руководство:** `UBUNTU_DEPLOYMENT_GUIDE.md`
- **План улучшений:** `IMPROVEMENTS_ROADMAP.md`
- **Результаты тестов:** `TESTING_RESULTS_2026-01-15.md`

---

## ✅ Чеклист

- [ ] SSH доступ к серверу настроен
- [ ] .env файл заполнен
- [ ] Развертывание выполнено (`deploy-to-ubuntu.ps1`)
- [ ] Статус проверен (`check-status.ps1`)
- [ ] Веб-интерфейс открывается (http://server-ip:8000)
- [ ] API работает (http://server-ip:8000/docs)

---

## 🎉 Готово!

Теперь вы можете полностью управлять Ubuntu сервером с Windows, не заходя в Linux терминал!

**Вопросы?** Все скрипты имеют встроенную справку:
```powershell
Get-Help .\deploy-to-ubuntu.ps1 -Detailed
Get-Help .\remote-logs.ps1 -Examples
```
