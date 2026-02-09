import zipfile
import os
from pathlib import Path

def create_zip(archive_name, source_dir):
    # Файлы и папки, которые МЫ ХОТИМ включить
    include_patterns = [
        "backend/",
        "frontend/",
        "database/",
        "data/",
        ".env",
        "requirements.txt",
        "README.md",
        "RUN_GUIDE.md",
        "SERVER_DEPLOYMENT.md",
        "SETUP_GUIDE.md",
        "TASK.md",
    ]
    
    # Файлы и папки, которые мы ТОЧНО НЕ ХОТИМ (даже внутри разрешенных директорий)
    exclude_patterns = [
        "venv",
        "__pycache__",
        ".pytest_cache",
        ".git",
        ".ipynb_checkpoints",
        "vectors_cache.json",
        "test_results.txt",
        "ВЕСЬ ЛОГ",
        "Новая папка",
    ]

    with zipfile.ZipFile(archive_name, 'w', zipfile.ZIP_DEFLATED) as zipf:
        # 1. Сначала добавляем конкретные файлы из корня
        for item in os.listdir(source_dir):
            item_path = Path(item)
            
            # Проверка на исключения
            if any(exc in item for exc in exclude_patterns):
                continue
                
            # Проверка: если это файл из списка разрешенных или папка из списка разрешенных
            is_included = False
            for pattern in include_patterns:
                if pattern.endswith('/') and item + '/' == pattern:
                    is_included = True
                    break
                if item == pattern:
                    is_included = True
                    break
            
            if is_included:
                if item_path.is_file():
                    zipf.write(item, item)
                    print(f"Added file: {item}")
                elif item_path.is_dir():
                    for root, dirs, files in os.walk(item):
                        # Фильтруем папки внутри
                        dirs[:] = [d for d in dirs if not any(exc in d for exc in exclude_patterns)]
                        for file in files:
                            if not any(exc in file for exc in exclude_patterns):
                                file_path = os.path.join(root, file)
                                zipf.write(file_path, file_path)
                    print(f"Added directory: {item}")

    print(f"\nSuccessfully created: {archive_name}")

if __name__ == "__main__":
    archive_name = "RAG_LANGCHAIN_DEPLOY.zip"
    source_dir = os.getcwd()
    create_zip(archive_name, source_dir)
