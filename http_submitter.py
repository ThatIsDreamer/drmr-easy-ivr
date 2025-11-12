"""
Модуль для отправки данных в Google Forms через HTTP-запросы
"""

import requests
import re
from bs4 import BeautifulSoup
from fake_data_generator import FakeDataGenerator
import time


class HttpSubmitter:
    """Класс для отправки формы через HTTP-запросы"""
    
    def __init__(self, form_url):
        """
        Инициализация HTTP submitter
        
        Args:
            form_url: URL формы Google Forms
        """
        self.form_url = form_url
        self.form_id = self._extract_form_id(form_url)
        self.submit_url = f"https://docs.google.com/forms/d/e/{self.form_id}/formResponse"
        self.data_generator = FakeDataGenerator()
        self.entry_ids = []
    
    def _extract_form_id(self, url):
        """
        Извлекает ID формы из URL
        
        Args:
            url: URL формы
            
        Returns:
            ID формы
        """
        # Паттерн для извлечения ID формы из URL
        # Пример: https://docs.google.com/forms/d/e/1FAIpQLSd.../viewform
        pattern = r'/forms/d/e/([a-zA-Z0-9_-]+)'
        match = re.search(pattern, url)
        if match:
            return match.group(1)
        raise ValueError(f"Не удалось извлечь ID формы из URL: {url}")
    
    def _get_form_structure(self):
        """
        Получает структуру формы (entry IDs полей)
        
        Returns:
            Список entry IDs
        """
        try:
            response = requests.get(self.form_url)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'html.parser')
            entry_ids = []
            
            # Поиск всех input полей с name, начинающимся с "entry."
            inputs = soup.find_all('input', {'name': re.compile(r'^entry\.\d+')})
            for inp in inputs:
                name = inp.get('name', '')
                if name.startswith('entry.'):
                    entry_id = name.split('.')[1]
                    if entry_id not in entry_ids:
                        entry_ids.append(entry_id)
            
            # Поиск textarea полей
            textareas = soup.find_all('textarea', {'name': re.compile(r'^entry\.\d+')})
            for textarea in textareas:
                name = textarea.get('name', '')
                if name.startswith('entry.'):
                    entry_id = name.split('.')[1]
                    if entry_id not in entry_ids:
                        entry_ids.append(entry_id)
            
            return entry_ids
        except Exception as e:
            print(f"Ошибка при получении структуры формы: {e}")
            # Возвращаем пустой список, будем использовать стандартные entry IDs
            return []
    
    def _detect_field_type(self, entry_id):
        """
        Определяет тип поля по entry_id (упрощенная версия)
        В реальности это сложнее, но для базовых типов достаточно
        
        Args:
            entry_id: ID поля
            
        Returns:
            Тип поля ('text', 'choice', 'checkbox')
        """
        # Это упрощенная логика, в реальности нужно парсить HTML формы
        # Для тестирования будем чередовать типы
        index = int(entry_id) if entry_id.isdigit() else hash(entry_id) % 3
        types = ['text', 'choice', 'checkbox']
        return types[index % len(types)]
    
    def _generate_field_data(self, entry_id, field_type='text', options=None):
        """
        Генерирует данные для конкретного поля
        
        Args:
            entry_id: ID поля
            field_type: Тип поля
            options: Список опций (для choice и checkbox)
            
        Returns:
            Данные для поля
        """
        if field_type == 'text':
            return self.data_generator.generate_short_text()
        elif field_type == 'choice':
            if options:
                return self.data_generator.generate_choice(options)
            return self.data_generator.generate_choice(['Вариант 1', 'Вариант 2', 'Вариант 3'])
        elif field_type == 'checkbox':
            if options:
                selected = self.data_generator.generate_checkboxes(options)
                return selected
            return self.data_generator.generate_checkboxes(['Опция 1', 'Опция 2', 'Опция 3'])
        else:
            return self.data_generator.generate_short_text()
    
    def submit_form(self, custom_data=None):
        """
        Отправляет форму с сгенерированными данными
        
        Args:
            custom_data: Словарь с кастомными данными {entry_id: value}
            
        Returns:
            True если успешно, False в противном случае
        """
        try:
            # Получаем структуру формы
            entry_ids = self._get_form_structure()
            
            if not entry_ids:
                # Если не удалось получить структуру, используем стандартные entry IDs
                print("Не удалось получить структуру формы, используем стандартные entry IDs")
                entry_ids = ['1', '2', '3']  # Базовые entry IDs для тестирования
            
            # Формируем данные для отправки
            form_data = {}
            
            for entry_id in entry_ids:
                if custom_data and entry_id in custom_data:
                    # Используем кастомные данные
                    form_data[f'entry.{entry_id}'] = custom_data[entry_id]
                else:
                    # Генерируем данные
                    field_type = self._detect_field_type(entry_id)
                    field_data = self._generate_field_data(entry_id, field_type)
                    
                    # Для чекбоксов нужно отправить каждую выбранную опцию отдельно
                    if isinstance(field_data, list):
                        for i, option in enumerate(field_data):
                            form_data[f'entry.{entry_id}'] = option
                    else:
                        form_data[f'entry.{entry_id}'] = field_data
            
            # Отправляем POST запрос
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
                'Referer': self.form_url
            }
            
            response = requests.post(self.submit_url, data=form_data, headers=headers, allow_redirects=False)
            
            # Google Forms возвращает 302 при успешной отправке
            if response.status_code in [200, 302]:
                print(f"Форма успешно отправлена! Статус: {response.status_code}")
                return True
            else:
                print(f"Ошибка при отправке формы. Статус: {response.status_code}")
                return False
                
        except Exception as e:
            print(f"Ошибка при отправке формы через HTTP: {e}")
            return False
    
    def submit_multiple(self, count=1, delay=1):
        """
        Отправляет форму несколько раз
        
        Args:
            count: Количество отправок
            delay: Задержка между отправками в секундах
            
        Returns:
            Количество успешных отправок
        """
        success_count = 0
        for i in range(count):
            print(f"Отправка {i+1}/{count}...")
            if self.submit_form():
                success_count += 1
            if i < count - 1:  # Не ждем после последней отправки
                time.sleep(delay)
        return success_count
    
    def generate_test_data(self, custom_data=None):
        """
        Генерирует тестовые данные и выводит их без отправки формы
        
        Args:
            custom_data: Словарь с кастомными данными {entry_id: value}
            
        Returns:
            Словарь с сгенерированными данными
        """
        try:
            # Получаем структуру формы
            entry_ids = self._get_form_structure()
            
            if not entry_ids:
                # Если не удалось получить структуру, используем стандартные entry IDs
                print("Не удалось получить структуру формы, используем стандартные entry IDs")
                entry_ids = ['1', '2', '3']  # Базовые entry IDs для тестирования
            
            # Формируем данные
            form_data = {}
            
            print("\n" + "=" * 60)
            print("ТЕСТОВЫЕ ДАННЫЕ (НЕ ОТПРАВЛЯЮТСЯ)")
            print("=" * 60)
            
            for entry_id in entry_ids:
                if custom_data and entry_id in custom_data:
                    # Используем кастомные данные
                    form_data[f'entry.{entry_id}'] = custom_data[entry_id]
                    print(f"Поле entry.{entry_id}: {custom_data[entry_id]}")
                else:
                    # Генерируем данные
                    field_type = self._detect_field_type(entry_id)
                    field_data = self._generate_field_data(entry_id, field_type)
                    
                    # Для чекбоксов нужно отправить каждую выбранную опцию отдельно
                    if isinstance(field_data, list):
                        form_data[f'entry.{entry_id}'] = field_data
                        print(f"Поле entry.{entry_id} (чекбоксы): {', '.join(field_data)}")
                    else:
                        form_data[f'entry.{entry_id}'] = field_data
                        print(f"Поле entry.{entry_id} ({field_type}): {field_data}")
            
            print("=" * 60)
            print("\n✓ Данные сгенерированы (форма НЕ отправлена)")
            
            return form_data
                
        except Exception as e:
            print(f"Ошибка при генерации тестовых данных: {e}")
            return {}

