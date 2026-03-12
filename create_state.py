import time
import os
from playwright.sync_api import sync_playwright

# --- ИМЯ ФАЙЛА, КОТОРЫЙ МЫ СОЗДАДИМ ---
SAFE_STATE_FILE = "Yoru-State-File-Json"

print("--- Скрипт создания безопасного state-файла ---")

# Проверяем, существует ли файл, и спрашиваем, нужно ли его перезаписать
if os.path.exists(SAFE_STATE_FILE):
    print(f"Файл '{SAFE_STATE_FILE}' уже существует.")
    answer = input("Хотите перезаписать его? (y/n): ")
    if answer.lower() != 'y':
        print("Отмена. Используйте существующий файл.")
        exit()

try:
    with sync_playwright() as p:
        # Запускаем браузер (не headless, чтобы ты мог видеть, что делаешь)
        browser = p.chromium.launch(headless=False, executable_path="C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe")
        context = browser.new_context()
        page = context.new_page()

        # 1. Открываем сайт Gamma
        page.goto("https://gamma.app/signin")
        print(f"Открываю сайт: {page.title()}")

        # --- ШАГ ДЛЯ РУЧНОГО ВХОДА ---
        print("\n" + "="*50)
        print("ПОЖАЛУЙСТА, ВОЙДИТЕ В СИСТЕМУ ВРУЧНУЮ В ОТКРЫТОМ ОКНЕ CHROME.")
        print("Когда войдете и увидите свой список проектов (дашборд),")
        input("Нажмите [Enter] в этой консоли, чтобы СОХРАНИТЬ сессию...")
        
        # 2. Сохраняем состояние (cookies и localStorage) в файл
        context.storage_state(path=SAFE_STATE_FILE)
        
        print("="*50 + "\n")
        print(f"УСПЕШНО! Безопасный state-файл сохранен как '{SAFE_STATE_FILE}'")
        print("Теперь вы можете запускать 'input.py'")
        
        context.close()
        browser.close()

except Exception as e:
    print(f"Произошла ошибка: {e}")

finally:
    print("Скрипт создания state завершен.")