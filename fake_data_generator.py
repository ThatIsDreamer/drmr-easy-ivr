"""
Генератор фейковых данных для заполнения Google Forms
Использует библиотеку Faker для создания реалистичных тестовых данных
"""

from faker import Faker
import random


class FakeDataGenerator:
    """Генератор фейковых данных для различных типов полей формы"""
    
    def __init__(self, locale='ru_RU'):
        """
        Инициализация генератора
        
        Args:
            locale: Локаль для генерации данных (по умолчанию русская)
        """
        self.fake = Faker(locale)
        self.fake_en = Faker('en_US')  # Для email и некоторых других полей
    
    def generate_text(self, min_length=5, max_length=50):
        """
        Генерирует случайный текст
        
        Args:
            min_length: Минимальная длина текста
            max_length: Максимальная длина текста
            
        Returns:
            Строка с случайным текстом
        """
        length = random.randint(min_length, max_length)
        return self.fake.text(max_nb_chars=length).replace('\n', ' ').strip()
    
    def generate_short_text(self):
        """Генерирует короткий текст (для коротких ответов)"""
        return self.fake.word() + ' ' + self.fake.word()
    
    def generate_long_text(self):
        """Генерирует длинный текст (для длинных ответов)"""
        return self.fake.text(max_nb_chars=200).replace('\n', ' ')
    
    def generate_name(self):
        """Генерирует полное имя"""
        return self.fake.name()
    
    def generate_first_name(self):
        """Генерирует имя"""
        return self.fake.first_name()
    
    def generate_last_name(self):
        """Генерирует фамилию"""
        return self.fake.last_name()
    
    def generate_email(self):
        """Генерирует email адрес"""
        return self.fake_en.email()
    
    def generate_choice(self, options):
        """
        Выбирает случайный вариант из списка опций
        
        Args:
            options: Список доступных опций
            
        Returns:
            Случайно выбранная опция
        """
        if not options:
            return None
        return random.choice(options)
    
    def generate_checkboxes(self, options, min_selected=1, max_selected=None):
        """
        Выбирает случайные чекбоксы из списка опций
        
        Args:
            options: Список доступных опций
            min_selected: Минимальное количество выбранных чекбоксов
            max_selected: Максимальное количество выбранных чекбоксов (по умолчанию все)
            
        Returns:
            Список выбранных опций
        """
        if not options:
            return []
        
        if max_selected is None:
            max_selected = len(options)
        
        max_selected = min(max_selected, len(options))
        min_selected = min(min_selected, max_selected)
        
        num_selected = random.randint(min_selected, max_selected)
        return random.sample(options, num_selected)
    
    def generate_random_data(self, field_type='text'):
        """
        Генерирует случайные данные в зависимости от типа поля
        
        Args:
            field_type: Тип поля ('text', 'short_text', 'long_text', 'name', 'email', 'choice', 'checkbox')
            
        Returns:
            Сгенерированные данные
        """
        generators = {
            'text': self.generate_text,
            'short_text': self.generate_short_text,
            'long_text': self.generate_long_text,
            'name': self.generate_name,
            'email': self.generate_email,
        }
        
        generator = generators.get(field_type, self.generate_text)
        return generator()

