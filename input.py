import os
import time
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError, Error as PlaywrightError

# --- ИМЯ ФАЙЛА СОСТОЯНИЯ (STATE) ---
# Этот файл должен находиться в той же папке, что и скрипт
STATE_FILE_PATH = "Yoru-State-File-Json"

print("--- Скрипт запущен в ПОЛНОСТЬЮ АВТОМАТИЧЕСКОМ режиме (с использованием state-файла) ---")

# --- Запрос пользователя ---
YOUR_PROMPT = input("Что хотите создать? (напиши запрос для презентации): ")
YOUR_PAGES = input("Сколько страниц хотите 'например, 8' (лимит до 10): ")
YOUR_LANGUAGE = input("На каком языке? (например, Русский или O'zbek tili): ")
YOUR_STYLE = input("Какой художественный стиль? (например, Иллюстрация, Фотореалистичный): ")
YOUR_EXPORT_FORMAT = input("В какой формат экспортировать? (введи ТОЧНО 'PDF' или 'PowerPoint'): ")


# --- Настройка папки для загрузок ---
download_dir = os.path.join(os.getcwd(), "downloads") # Создаст папку "downloads" рядом со скриптом
if not os.path.exists(download_dir):
    os.makedirs(download_dir)
print(f"--- Файлы будут сохраняться в: {download_dir} ---")

# --- Проверка наличия state-файла ---
if not os.path.exists(STATE_FILE_PATH):
    print(f"ОШИБКА: Файл состояния '{STATE_FILE_PATH}' не найден.")
    print("Убедитесь, что файл находится в той же папке, что и этот скрипт.")
    print("Вам нужно запустить 'create_state.py' для создания этого файла.")
    exit()

# --- Основная логика скрипта ---
try:
    with sync_playwright() as p:
        # Установите headless=True для фонового режима
        browser = p.chromium.launch(headless=False, executable_path="C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe") 
        
        # --- Создаем контекст С ИСПОЛЬЗОВАНИЕМ СОХРАНЕННОГО СОСТОЯНИЯ ---
        print(f"Загружаю состояние из файла: {STATE_FILE_PATH}")
        context = browser.new_context(
            storage_state=STATE_FILE_PATH,  # <-- ВОТ ГДЕ ПРОИСХОДИТ МАГИЯ
            viewport={'width': 1920, 'height': 1080},
            accept_downloads=True # Разрешаем загрузки
        )
        page = context.new_page()

        # 1. Открываем сайт Gamma (сразу главную страницу, так как мы должны быть залогинены)
        page.goto("https://gamma.app/", timeout=60000)
        print(f"Открываю сайт: {page.title()}")

        # --- ШАГИ ДЛЯ ВХОДА БОЛЬШЕ НЕ НУЖНЫ, МЫ ИСПОЛЬЗУЕМ STATE ---
        print("Вход выполнен (с использованием state). Ждем загрузки дашборда...")
        
        # Ждем перехода на дашборд, чтобы убедиться, что логин прошел
        page.wait_for_url("https://gamma.app/dashboard", timeout=30000)
        print("Дашборд загружен.")

        # 6. Нажимаем "Создать новый" 
        print("Ищу кнопку 'Создать новый'.")
        # Увеличиваем таймаут, т.к. дашборд может грузиться долго
        page.locator("[data-testid='create-from-ai-button']").click(timeout=30000)

        # 7. Нажимаем "Сгенерировать"
        print("Нажимаю 'Сгенерировать'...")
        page.locator("h2:has-text('Сгенерировать')").locator("xpath=./ancestor::div[4]").click()

        # 8. Выбираем "Презентация"
        print("Выбираю 'Презентация'...")
        page.get_by_role("button", name="Презентация").click()

        # 9. Выбираем количество страниц
        print(f"Выбираю '{YOUR_PAGES}' страниц...")
        page.locator("button:has-text('cards')").click()
        page.locator(f"button[role='menuitemradio'][value='{YOUR_PAGES}']").click()
        
        # 9.5. Выбираем язык
        print(f"Выбираю язык '{YOUR_LANGUAGE}'...")
        # Кнопка выбора языка (с иконкой)
        page.locator("button:has(>[data-icon*='language'])").click()
        # Ищем язык (поддерживает ' в названии)
        page.locator(f"button[role='menuitemradio']:has(p:text-is('{YOUR_LANGUAGE}'))").click()

        # 10. Вводим запрос
        print(f"Ввожу запрос: {YOUR_PROMPT}")
        page.locator("[data-testid='ai-content-editor']").fill(YOUR_PROMPT)

        # 10.5. Нажимаем "Создать конспект"
        print("Нажимаю 'Создать конспект'...")
        page.locator("button:has-text('Создать конспект')").click()

        # 10.6. Выбираем художественный стиль
        print(f"Ищу стиль '{YOUR_STYLE}'... (ждем до 30 сек)")
        # Ожидаем появления стиля, это может занять время
        style_button = page.locator(f"p:text-is('{YOUR_STYLE}')").locator("xpath=./ancestor::div[3]")
        style_button.wait_for(state="visible", timeout=30000)
        style_button.click()
        print(f"Выбрал стиль: {YOUR_STYLE}")
        
        # 11. Нажимаем "Сгенерировать" (финальная кнопка)
        print("Нажимаю финальную кнопку 'Сгенерировать'...")
        # Используем get_by_role, чтобы не перепутать с другими
        page.get_by_role("button", name="Сгенерировать").click()

        print("ГОТОВО! Скрипт отправил финальный запрос. Теперь ждем генерации презентации...")

        # 12. Ждем 15 секунд, пока презентация генерируется
        # Это одна из немногих ситуаций, где "сон" оправдан,
        # так как мы ждем завершения фонового процесса (AI-генерации).
        print("Жду 15 секунд, пока презентация генерируется...")
        page.wait_for_timeout(15000) 
        print("Презентация (предположительно) готова!")

        # 13. Нажимаем "Поделиться"
        print("Ищу и нажимаю 'Поделиться'...")
        # Ждем появления кнопки, она может появиться не сразу
        share_button = page.locator("[data-guider-highlight='share-button']")
        share_button.wait_for(state="visible", timeout=30000)
        share_button.click()

        # 14. Нажимаем на вкладку "Экспорт"
        print("Ищу вкладку 'Экспорт'...")
        # Ждем появления модального окна и нажимаем
        page.get_by_role("button", name="Экспорт", exact=True).click(timeout=15000)

        # 15. ВЫБИРАЕМ ФОРМАТ И СКАЧИВАЕМ ФАЙЛ
        
        print(f"Выбран формат: {YOUR_EXPORT_FORMAT}")
        print(f"Ожидаю загрузку файла '{YOUR_EXPORT_FORMAT}'...")

        # --- НОВАЯ ЛОГИКА ЗАГРУЗКИ PLAYWRIGHT ---
        # Мы должны "слушать" событие загрузки ДО того, как нажали кнопку
        with page.expect_download() as download_info:
            if YOUR_EXPORT_FORMAT.lower() == 'pdf':
                print("Ищу кнопку 'Экспорт в PDF'...")
                pdf_button = page.locator("button:has-text('Экспорт в PDF')")
                
                # Проверяем, неактивна ли кнопка (значит, PDF уже генерируется)
                if pdf_button.is_disabled():
                    print("Кнопка PDF неактивна (это нормально, PDF генерируется). Ждем...")
                else:
                    print("Кнопка PDF активна. Нажимаю...")
                    pdf_button.click()
            
            elif YOUR_EXPORT_FORMAT.lower() == 'powerpoint':
                print("Ищу кнопку 'Экспорт в PowerPoint'...")
                page.locator("button:has-text('Экспорт в PowerPoint')").click()
            
            else:
                print(f"ОШИБКА: Неизвестный формат '{YOUR_EXPORT_FORMAT}'. Ожидался 'PDF' или 'PowerPoint'.")
                raise Exception("Неизвестный формат")

        # Ожидаем завершения загрузки
        download = download_info.value
        
        # Создаем путь для сохранения файла
        file_path = os.path.join(download_dir, download.suggested_filename)
        
        # Сохраняем файл
        download.save_as(file_path)
        print(f"Файл '{download.suggested_filename}' успешно сохранен в: {file_path}")
        
        print(f"ЗАВЕРШЕНО!")


except (PlaywrightTimeoutError, PlaywrightError) as e:
    print(f"\n--- ПРОИЗОШЛА ОШИБКА PLAYWRIGHT ---")
    print(f"ОШИБКА: {e}")
    print("Возможно, селектор изменился на сайте, или сайт загружался слишком долго.")
    print(f"ИЛИ: Ваша сессия в '{STATE_FILE_PATH}' могла устареть. Попробуйте запустить 'create_state.py' заново.")

except Exception as e:
    print(f"\n--- ПРОИЗОШЛА ОБЩАЯ ОШИБКА ---")
    print(f"ОШИБКА: {e}")

finally:
    # 9. Оставляем браузер открытым на 30 секунд, чтобы ты мог увидеть результат
    print("Оставляю браузер открытым на 30 секунд...")
    time.sleep(30) # time.sleep здесь используется намеренно, чтобы вы успели посмотреть
    if 'context' in locals():
        context.close()
    if 'browser' in locals():
        browser.close()
    print("Скрипт завершен.")