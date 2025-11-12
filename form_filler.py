"""
Основной класс для заполнения Google Forms
Объединяет HTTP и браузерные методы
"""

from http_submitter import HttpSubmitter
from browser_filler import BrowserFiller


class FormFiller:
    """Основной класс для автоматизации заполнения Google Forms"""
    
    def __init__(self, form_url, method='http'):
        """
        Инициализация FormFiller
        
        Args:
            form_url: URL формы Google Forms
            method: Метод заполнения ('http' или 'browser')
        """
        self.form_url = form_url
        self.method = method.lower()
        
        if self.method == 'http':
            self.submitter = HttpSubmitter(form_url)
            self.filler = None
        elif self.method == 'browser':
            self.filler = BrowserFiller(form_url)
            self.submitter = None
        else:
            raise ValueError(f"Неизвестный метод: {method}. Используйте 'http' или 'browser'")
    
    def fill_and_submit(self, custom_data=None, predefined_answers=None):
        """
        Заполняет и отправляет форму
        
        Args:
            custom_data: Кастомные данные (только для HTTP метода)
            predefined_answers: Предопределенные ответы для каждого вопроса (только для browser метода)
            
        Returns:
            True если успешно, False в противном случае
        """
        if self.method == 'http':
            return self.submitter.submit_form(custom_data)
        elif self.method == 'browser':
            return self.filler.fill_and_submit(predefined_answers)
        else:
            return False
    
    def submit_multiple(self, count=1, delay=1):
        """
        Отправляет форму несколько раз (только для HTTP метода)
        
        Args:
            count: Количество отправок
            delay: Задержка между отправками в секундах
            
        Returns:
            Количество успешных отправок
        """
        if self.method == 'http':
            return self.submitter.submit_multiple(count, delay)
        else:
            print("Метод submit_multiple доступен только для HTTP метода")
            success_count = 0
            for i in range(count):
                if self.fill_and_submit():
                    success_count += 1
                if i < count - 1:
                    import time
                    time.sleep(delay)
            return success_count
    
    def generate_test_data(self, custom_data=None):
        """
        Генерирует тестовые данные и выводит их без отправки/заполнения
        
        Args:
            custom_data: Кастомные данные (только для HTTP метода)
            
        Returns:
            Для HTTP: словарь с сгенерированными данными
            Для browser: True если успешно заполнено, False в противном случае
        """
        if self.method == 'http':
            return self.submitter.generate_test_data(custom_data)
        elif self.method == 'browser':
            return self.filler.generate_test_data()
        else:
            return {}
    
    def close(self):
        """Закрывает ресурсы (браузер для browser метода)"""
        if self.filler:
            self.filler.close()

