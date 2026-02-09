# Полный цикл тестирования RAG системы
# 1. Индексация (турбо)
# 2. Проверка БД
# 3. Тестирование вопросов
# 4. Запуск чата

Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "🚀 ПОЛНЫЙ ЦИКЛ ТЕСТИРОВАНИЯ RAG" -ForegroundColor Cyan
Write-Host "========================================`n" -ForegroundColor Cyan

# Проверка VPN
Write-Host "⚠️  ВАЖНО: Убедитесь, что VPN включен!" -ForegroundColor Yellow
$continue = Read-Host "Продолжить? (y/n)"
if ($continue -ne "y") {
    Write-Host "❌ Тест отменен" -ForegroundColor Red
    exit
}

# Шаг 1: Турбо-индексация
Write-Host "`n📚 ШАГ 1: ТУРБО-ИНДЕКСАЦИЯ" -ForegroundColor Green
Write-Host "Запуск debug_indexing_turbo.py...`n" -ForegroundColor Gray

.\venv\Scripts\python.exe debug_indexing_turbo.py

if ($LASTEXITCODE -ne 0) {
    Write-Host "`n❌ Ошибка индексации! Проверьте VPN и повторите." -ForegroundColor Red
    exit
}

Write-Host "`n✅ Индексация завершена!" -ForegroundColor Green
Start-Sleep -Seconds 2

# Шаг 2: Тестирование вопросов
Write-Host "`n🧪 ШАГ 2: ТЕСТИРОВАНИЕ ВОПРОСОВ" -ForegroundColor Green
Write-Host "Запуск test_all_question_types.py...`n" -ForegroundColor Gray

.\venv\Scripts\python.exe test_all_question_types.py

Write-Host "`n✅ Тестирование завершено!" -ForegroundColor Green
Start-Sleep -Seconds 2

# Шаг 3: Запуск серверов
Write-Host "`n🌐 ШАГ 3: ЗАПУСК СЕРВЕРОВ" -ForegroundColor Green
Write-Host "Сейчас откроются два окна:" -ForegroundColor Gray
Write-Host "  1. Backend (FastAPI)" -ForegroundColor Gray
Write-Host "  2. Frontend (Live Server)`n" -ForegroundColor Gray

$startServers = Read-Host "Запустить серверы? (y/n)"
if ($startServers -eq "y") {
    # Backend
    Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PWD'; .\venv\Scripts\python.exe -m uvicorn backend.api.main:app --reload --host 0.0.0.0 --port 8000"
    
    Write-Host "`n✅ Backend запущен на http://localhost:8000" -ForegroundColor Green
    Write-Host "✅ Frontend доступен через Live Server" -ForegroundColor Green
    Write-Host "`n📝 Теперь откройте frontend/index.html в браузере" -ForegroundColor Cyan
    Write-Host "   и протестируйте следующие вопросы:" -ForegroundColor Cyan
    Write-Host "`n   1. 'Расскажи про главу 17'" -ForegroundColor White
    Write-Host "   2. 'Сколько всего глав в книге?'" -ForegroundColor White
    Write-Host "   3. 'Кто главный герой?'" -ForegroundColor White
    Write-Host "   4. 'Что происходит в главе 20?'" -ForegroundColor White
}

Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "✨ ГОТОВО!" -ForegroundColor Cyan
Write-Host "========================================`n" -ForegroundColor Cyan