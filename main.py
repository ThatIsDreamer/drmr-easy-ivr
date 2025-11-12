"""
Главный файл для автоматизации заполнения Google Forms
Поддерживает два метода: HTTP запросы и браузерная автоматизация
"""

import sys
import os
from form_filler import FormFiller
from response_baker import ResponseBaker, create_default_responses


def clear_screen():
    """Очищает экран консоли"""
    os.system('cls' if os.name == 'nt' else 'clear')


def print_header():
    """Выводит заголовок программы"""
    print("=" * 60)
    print("  АВТОМАТИЗАЦИЯ ЗАПОЛНЕНИЯ GOOGLE FORMS")
    print("=" * 60)
    print()


def print_menu():
    """Выводит главное меню"""
    print("\n" + "-" * 60)
    print("ГЛАВНОЕ МЕНЮ")
    print("-" * 60)
    print("1. Заполнить форму через HTTP запросы")
    print("2. Заполнить форму через браузер (Chrome)")
    print("3. Тестовый режим (показать данные без отправки)")
    print("4. Заполнить форму с предопределенными ответами (baked responses)")
    print("5. Выход")
    print("-" * 60)


def get_user_choice(prompt, valid_choices=None):
    """
    Получает выбор пользователя с валидацией
    
    Args:
        prompt: Текст запроса
        valid_choices: Список допустимых значений (None = любое значение)
        
    Returns:
        Выбор пользователя
    """
    while True:
        try:
            choice = input(prompt).strip()
            if valid_choices is None or choice in valid_choices:
                return choice
            else:
                print(f"Пожалуйста, выберите один из вариантов: {', '.join(valid_choices)}")
        except KeyboardInterrupt:
            print("\n\nПрервано пользователем")
            sys.exit(0)


def get_form_url():
    """Получает URL формы от пользователя"""
    print("\n" + "-" * 60)
    print("ВВОД URL ФОРМЫ")
    print("-" * 60)
    print("Введите URL формы Google Forms")
    print("Пример: https://docs.google.com/forms/d/e/1FAIpQLSd.../viewform")
    print()
    
    while True:
        url = input("URL формы: ").strip()
        if url.startswith('http') and 'docs.google.com/forms' in url:
            return url
        elif url == '':
            print("URL не может быть пустым!")
        else:
            print("Неверный формат URL! Убедитесь, что это ссылка на Google Forms.")


def get_submission_count():
    """Получает количество отправок от пользователя"""
    print("\n" + "-" * 60)
    print("КОЛИЧЕСТВО ОТПРАВОК")
    print("-" * 60)
    
    while True:
        try:
            count_input = input("Сколько раз отправить форму? (по умолчанию 1): ").strip()
            if count_input == '':
                return 1
            count = int(count_input)
            if count > 0:
                return count
            else:
                print("Количество должно быть больше 0!")
        except ValueError:
            print("Пожалуйста, введите целое число!")


def get_delay():
    """Получает задержку между отправками"""
    print("\n" + "-" * 60)
    print("ЗАДЕРЖКА МЕЖДУ ОТПРАВКАМИ")
    print("-" * 60)
    
    while True:
        try:
            delay_input = input("Задержка между отправками в секундах (по умолчанию 1.0): ").strip()
            if delay_input == '':
                return 1.0
            delay = float(delay_input)
            if delay >= 0:
                return delay
            else:
                print("Задержка не может быть отрицательной!")
        except ValueError:
            print("Пожалуйста, введите число!")


def get_headless_mode():
    """Получает выбор headless режима для браузера"""
    print("\n" + "-" * 60)
    print("РЕЖИМ БРАУЗЕРА")
    print("-" * 60)
    print("1. Обычный режим (браузер будет виден)")
    print("2. Headless режим (браузер скрыт)")
    
    choice = get_user_choice("Выберите режим (1/2, по умолчанию 1): ", ['1', '2', ''])
    return choice == '2'


def run_http_method():
    """Запускает заполнение формы через HTTP метод"""
    url = get_form_url()
    count = get_submission_count()
    delay = 1.0
    
    if count > 1:
        delay = get_delay()
    
    print("\n" + "=" * 60)
    print("НАСТРОЙКИ")
    print("=" * 60)
    print(f"Метод: HTTP запросы")
    print(f"URL формы: {url}")
    print(f"Количество отправок: {count}")
    if count > 1:
        print(f"Задержка: {delay} сек")
    print("=" * 60)
    
    confirm = get_user_choice("\nПродолжить? (y/n): ", ['y', 'n', 'Y', 'N', ''])
    if confirm.lower() != 'y' and confirm != '':
        print("Отменено")
        return
    
    try:
        form_filler = FormFiller(url, method='http')
        
        if count == 1:
            print("\nОтправка формы...")
            success = form_filler.fill_and_submit()
            if success:
                print("\n✓ Форма успешно отправлена!")
            else:
                print("\n✗ Ошибка при отправке формы")
        else:
            print(f"\nОтправка {count} форм...")
            success_count = form_filler.submit_multiple(count, delay)
            print(f"\n✓ Успешно отправлено: {success_count}/{count}")
            if success_count < count:
                print(f"✗ Не удалось отправить: {count - success_count} форм")
        
        form_filler.close()
        
    except KeyboardInterrupt:
        print("\n\nПрервано пользователем")
        if 'form_filler' in locals():
            form_filler.close()
    except Exception as e:
        print(f"\n✗ Ошибка: {e}")
        if 'form_filler' in locals():
            form_filler.close()


def run_browser_method():
    """Запускает заполнение формы через браузерный метод"""
    url = get_form_url()
    count = get_submission_count()
    headless = get_headless_mode()
    delay = 1.0
    
    if count > 1:
        delay = get_delay()
    
    print("\n" + "=" * 60)
    print("НАСТРОЙКИ")
    print("=" * 60)
    print(f"Метод: Браузерная автоматизация (Chrome)")
    print(f"URL формы: {url}")
    print(f"Количество отправок: {count}")
    print(f"Headless режим: {'Да' if headless else 'Нет'}")
    if count > 1:
        print(f"Задержка: {delay} сек")
    print("=" * 60)
    
    confirm = get_user_choice("\nПродолжить? (y/n): ", ['y', 'n', 'Y', 'N', ''])
    if confirm.lower() != 'y' and confirm != '':
        print("Отменено")
        return
    
    try:
        form_filler = FormFiller(url, method='browser')
        form_filler.filler.headless = headless
        
        success_count = 0
        for i in range(count):
            print(f"\nОтправка {i+1}/{count}...")
            if form_filler.fill_and_submit():
                success_count += 1
                print(f"✓ Форма {i+1} успешно отправлена!")
            else:
                print(f"✗ Ошибка при отправке формы {i+1}")
            
            if i < count - 1:
                import time
                print(f"Ожидание {delay} сек...")
                time.sleep(delay)
        
        print(f"\n✓ Успешно отправлено: {success_count}/{count}")
        if success_count < count:
            print(f"✗ Не удалось отправить: {count - success_count} форм")
        
        form_filler.close()
        
    except KeyboardInterrupt:
        print("\n\nПрервано пользователем")
        if 'form_filler' in locals():
            form_filler.close()
    except Exception as e:
        print(f"\n✗ Ошибка: {e}")
        if 'form_filler' in locals():
            form_filler.close()


def get_response_range():
    """Получает диапазон ответов от пользователя"""
    print("\n" + "-" * 60)
    print("ВЫБОР ДИАПАЗОНА ОТВЕТОВ")
    print("-" * 60)
    print("Доступно 150 предопределенных ответов")
    
    while True:
        try:
            start_input = input("Начальный номер ответа (1-150): ").strip()
            if start_input == '':
                start = 1
            else:
                start = int(start_input)
            
            if start < 1 or start > 150:
                print("Номер должен быть от 1 до 150!")
                continue
            
            end_input = input("Конечный номер ответа (1-150, включительно): ").strip()
            if end_input == '':
                end = start
            else:
                end = int(end_input)
            
            if end < start or end > 150:
                print(f"Конечный номер должен быть от {start} до 150!")
                continue
            
            return start, end
        except ValueError:
            print("Пожалуйста, введите целое число!")


def run_baked_responses():
    """Запускает заполнение формы с предопределенными ответами"""
    print("\n" + "=" * 60)
    print("ЗАПОЛНЕНИЕ С ПРЕДОПРЕДЕЛЕННЫМИ ОТВЕТАМИ")
    print("=" * 60)
    
    # Проверяем, существует ли файл с ответами
    baker = ResponseBaker()
    if not baker.load_responses():
        print("\nФайл с предопределенными ответами не найден.")
        print("Создать новый файл с ответами? (y/n): ", end='')
        choice = input().strip().lower()
        if choice == 'y':
            print("\nГенерация предопределенных ответов...")
            baker = create_default_responses()
        else:
            print("Отменено")
            return
    
    url = get_form_url()
    start, end = get_response_range()
    
    # Выбор режима браузера
    print("\n" + "-" * 60)
    print("РЕЖИМ БРАУЗЕРА")
    print("-" * 60)
    print("1. Обычный режим (браузер будет виден)")
    print("2. Headless режим (браузер скрыт)")
    print("-" * 60)
    
    headless_choice = get_user_choice("Выберите режим (1/2, по умолчанию 1): ", ['1', '2', ''])
    headless = headless_choice == '2'
    
    print("\n" + "=" * 60)
    print("НАСТРОЙКИ")
    print("=" * 60)
    print(f"URL формы: {url}")
    print(f"Диапазон ответов: {start}-{end} (всего {end - start + 1} ответов)")
    print(f"Режим браузера: {'Headless (скрыт)' if headless else 'Обычный (видимый)'}")
    print("=" * 60)
    
    confirm = get_user_choice("\nПродолжить? (y/n): ", ['y', 'n', 'Y', 'N', ''])
    if confirm.lower() != 'y' and confirm != '':
        print("Отменено")
        return
    
    try:
        # Получаем диапазон ответов
        responses = baker.get_responses_range(start, end)
        
        success_count = 0
        for idx, predefined_answers in enumerate(responses, start=start):
            print(f"\n{'='*60}")
            print(f"Отправка ответа {idx}/{end}")
            print(f"{'='*60}")
            print(f"Ответы: {predefined_answers}")
            
            # Создаем новый экземпляр FormFiller для каждого ответа
            # Это гарантирует, что браузер открывается заново для каждого ответа
            form_filler = FormFiller(url, method='browser')
            # Устанавливаем headless режим
            form_filler.filler.headless = headless
            
            try:
                # Открываем браузер, заполняем форму и отправляем
                if form_filler.fill_and_submit(predefined_answers=predefined_answers):
                    success_count += 1
                    print(f"✓ Ответ {idx} успешно отправлен!")
                else:
                    print(f"✗ Ошибка при отправке ответа {idx}")
            finally:
                # Закрываем браузер после каждой отправки
                form_filler.close()
            
            # Небольшая задержка между отправками
            if idx < end:
                import time
                time.sleep(1)
        
        print(f"\n{'='*60}")
        print(f"ЗАВЕРШЕНО")
        print(f"{'='*60}")
        print(f"Успешно отправлено: {success_count}/{end - start + 1}")
        
    except KeyboardInterrupt:
        print("\n\nПрервано пользователем")
        if 'form_filler' in locals():
            form_filler.close()
    except Exception as e:
        print(f"\n✗ Ошибка: {e}")
        import traceback
        traceback.print_exc()
        if 'form_filler' in locals():
            form_filler.close()


def run_test_mode():
    """Запускает тестовый режим - показывает данные без отправки"""
    print("\n" + "-" * 60)
    print("ТЕСТОВЫЙ РЕЖИМ")
    print("-" * 60)
    print("Выберите метод для генерации тестовых данных:")
    print("1. HTTP метод")
    print("2. Браузерный метод")
    print("-" * 60)
    
    method_choice = get_user_choice("\nВыберите метод (1/2): ", ['1', '2'])
    
    url = get_form_url()
    
    print("\n" + "=" * 60)
    print("НАСТРОЙКИ ТЕСТОВОГО РЕЖИМА")
    print("=" * 60)
    print(f"Метод: {'HTTP запросы' if method_choice == '1' else 'Браузерная автоматизация'}")
    print(f"URL формы: {url}")
    print("Режим: ТЕСТОВЫЙ (данные не отправляются)")
    print("=" * 60)
    
    confirm = get_user_choice("\nПродолжить? (y/n): ", ['y', 'n', 'Y', 'N', ''])
    if confirm.lower() != 'y' and confirm != '':
        print("Отменено")
        return
    
    try:
        form_filler = FormFiller(url, method='http' if method_choice == '1' else 'browser')
        
        # Для браузерного метода устанавливаем headless режим, если нужно
        if method_choice == '2':
            headless = get_headless_mode()
            form_filler.filler.headless = headless
        
        # Генерируем и выводим тестовые данные
        form_filler.generate_test_data()
        
        # Для браузерного метода ждем подтверждения перед закрытием
        if method_choice == '2':
            input("\nНажмите Enter для закрытия браузера...")
        
        form_filler.close()
        
    except KeyboardInterrupt:
        print("\n\nПрервано пользователем")
        if 'form_filler' in locals():
            form_filler.close()
    except Exception as e:
        print(f"\n✗ Ошибка: {e}")
        if 'form_filler' in locals():
            form_filler.close()


def main():
    """Главная функция с интерактивным меню"""
    clear_screen()
    print_header()
    
    while True:
        print_menu()
        choice = get_user_choice("\nВыберите пункт меню (1-5): ", ['1', '2', '3', '4', '5'])
        
        if choice == '1':
            run_http_method()
            input("\nНажмите Enter для продолжения...")
            clear_screen()
            print_header()
        elif choice == '2':
            run_browser_method()
            input("\nНажмите Enter для продолжения...")
            clear_screen()
            print_header()
        elif choice == '3':
            run_test_mode()
            input("\nНажмите Enter для продолжения...")
            clear_screen()
            print_header()
        elif choice == '4':
            run_baked_responses()
            input("\nНажмите Enter для продолжения...")
            clear_screen()
            print_header()
        elif choice == '5':
            print("\nДо свидания!")
            sys.exit(0)


if __name__ == "__main__":
    main()

