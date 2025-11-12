"""
Модуль для генерации предопределенных ответов (baked responses) с заданными вероятностями
"""

import random
import json
import os
from typing import List, Dict


class ResponseBaker:
    """Класс для генерации и управления предопределенными ответами"""
    
    def __init__(self, total_responses=150):
        """
        Инициализация ResponseBaker
        
        Args:
            total_responses: Общее количество ответов для генерации
        """
        self.total_responses = total_responses
        self.responses_file = "baked_responses.json"
        self.responses = []
    
    def generate_responses(self, probabilities_list: List[List[float]]):
        """
        Генерирует предопределенные ответы на основе вероятностей
        
        Args:
            probabilities_list: Список списков вероятностей для каждого вопроса
                               Каждый внутренний список - вероятности вариантов для одного вопроса
        
        Returns:
            Список ответов, где каждый ответ - список выбранных вариантов для каждого вопроса
        """
        responses = []
        
        # Генерируем ответы для каждого из total_responses
        for response_num in range(self.total_responses):
            response = []
            
            for question_idx, probabilities in enumerate(probabilities_list):
                # Выбираем вариант на основе вероятностей
                selected_option = self._select_by_probability(probabilities)
                response.append(selected_option)
            
            responses.append(response)
        
        # Перемешиваем ответы для случайного порядка
        random.shuffle(responses)
        
        self.responses = responses
        return responses
    
    def _select_by_probability(self, probabilities: List[float]) -> int:
        """
        Выбирает вариант на основе вероятностей
        
        Args:
            probabilities: Список вероятностей для каждого варианта
        
        Returns:
            Индекс выбранного варианта (0-based)
        """
        rand = random.random()
        cumulative = 0.0
        
        for idx, prob in enumerate(probabilities):
            cumulative += prob
            if rand <= cumulative:
                return idx
        
        # Если что-то пошло не так, возвращаем последний вариант
        return len(probabilities) - 1
    
    def save_responses(self, filename=None):
        """
        Сохраняет ответы в JSON файл
        
        Args:
            filename: Имя файла для сохранения (по умолчанию baked_responses.json)
        """
        if not self.responses:
            raise ValueError("Нет ответов для сохранения. Сначала сгенерируйте ответы.")
        
        filename = filename or self.responses_file
        
        data = {
            'total_responses': self.total_responses,
            'responses': self.responses
        }
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        print(f"✓ Ответы сохранены в {filename}")
    
    def load_responses(self, filename=None):
        """
        Загружает ответы из JSON файла
        
        Args:
            filename: Имя файла для загрузки (по умолчанию baked_responses.json)
        
        Returns:
            True если успешно загружено, False в противном случае
        """
        filename = filename or self.responses_file
        
        if not os.path.exists(filename):
            print(f"Файл {filename} не найден")
            return False
        
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            self.total_responses = data.get('total_responses', 150)
            self.responses = data.get('responses', [])
            
            print(f"✓ Загружено {len(self.responses)} ответов из {filename}")
            return True
        except Exception as e:
            print(f"Ошибка при загрузке ответов: {e}")
            return False
    
    def get_response(self, response_number: int) -> List[int]:
        """
        Получает ответ по номеру (1-based)
        
        Args:
            response_number: Номер ответа (от 1 до total_responses)
        
        Returns:
            Список выбранных вариантов для каждого вопроса
        """
        if not self.responses:
            raise ValueError("Ответы не загружены. Сначала загрузите или сгенерируйте ответы.")
        
        if response_number < 1 or response_number > len(self.responses):
            raise ValueError(f"Номер ответа должен быть от 1 до {len(self.responses)}")
        
        return self.responses[response_number - 1]
    
    def get_responses_range(self, start: int, end: int) -> List[List[int]]:
        """
        Получает диапазон ответов
        
        Args:
            start: Начальный номер ответа (1-based)
            end: Конечный номер ответа (1-based, включительно)
        
        Returns:
            Список ответов
        """
        if not self.responses:
            raise ValueError("Ответы не загружены. Сначала загрузите или сгенерируйте ответы.")
        
        if start < 1 or end > len(self.responses) or start > end:
            raise ValueError(f"Неверный диапазон. Должен быть от 1 до {len(self.responses)}")
        
        return self.responses[start - 1:end]
    
    def verify_probabilities(self, probabilities_list: List[List[float]], tolerance=0.05):
        """
        Проверяет, соответствуют ли сгенерированные ответы заданным вероятностям
        
        Args:
            probabilities_list: Список списков вероятностей
            tolerance: Допустимое отклонение (по умолчанию 0.05 = 5%)
        
        Returns:
            True если все вероятности в пределах допуска, False в противном случае
        """
        if not self.responses:
            print("Нет ответов для проверки")
            return False
        
        all_ok = True
        
        for question_idx, expected_probs in enumerate(probabilities_list):
            # Подсчитываем частоту выбора каждого варианта
            counts = [0] * len(expected_probs)
            
            for response in self.responses:
                selected = response[question_idx]
                if 0 <= selected < len(counts):
                    counts[selected] += 1
            
            # Вычисляем фактические вероятности
            total = len(self.responses)
            actual_probs = [count / total for count in counts]
            
            # Проверяем отклонения
            print(f"\nВопрос {question_idx + 1}:")
            for option_idx, (expected, actual) in enumerate(zip(expected_probs, actual_probs)):
                diff = abs(expected - actual)
                status = "✓" if diff <= tolerance else "✗"
                print(f"  Вариант {option_idx + 1}: ожидалось {expected:.3f}, получено {actual:.3f}, разница {diff:.3f} {status}")
                if diff > tolerance:
                    all_ok = False
        
        return all_ok


def generate_multiple_choice_response(probabilities: List[float]) -> List[int]:
    """
    Генерирует ответ для множественного выбора, где каждый вариант выбирается независимо
    
    Args:
        probabilities: Список вероятностей выбора каждого варианта (могут быть > 1)
    
    Returns:
        Список индексов выбранных вариантов
    """
    selected = []
    for idx, prob in enumerate(probabilities):
        if random.random() < prob:
            selected.append(idx)
    # Если ничего не выбрано, выбираем хотя бы один случайный вариант
    if not selected:
        selected = [random.randint(0, len(probabilities) - 1)]
    return selected


def select_by_probability(probabilities: List[float]) -> int:
    """
    Выбирает вариант на основе вероятностей (вспомогательная функция)
    
    Args:
        probabilities: Список вероятностей для каждого варианта
    
    Returns:
        Индекс выбранного варианта (0-based)
    """
    rand = random.random()
    cumulative = 0.0
    
    for idx, prob in enumerate(probabilities):
        cumulative += prob
        if rand <= cumulative:
            return idx
    
    # Если что-то пошло не так, возвращаем последний вариант
    return len(probabilities) - 1


def create_default_responses():
    """Создает предопределенные ответы с заданными вероятностями"""
    baker = ResponseBaker(total_responses=150)
    
    # Определяем вероятности для каждого вопроса
    probabilities_q1 = [0.1, 0.1, 0.3, 0.399, 0.001]
    scale_probabilities_1 = [0.02, 0.05, 0.15, 0.46, 0.30]
    scale_probabilities_2 = [0.29, 0.34, 0.24, 0.07, 0.06]
    scale_probabilities_3 = [0.06, 0.17, 0.5, 0.2, 0.07]
    probabilities_q11 = [0.13, 0.8, 0.07]
    probabilities_q2 = [0.6, 0.8, 0.8, 0.8, 0.6, 0.8, 0.7, 0.7]  # Множественный выбор
    
    # Генерируем ответы вручную для правильной обработки множественного выбора
    responses = []
    random.seed(42)  # Для воспроизводимости
    
    for response_num in range(150):
        response = []
        
        # Вопрос 1: одиночный выбор
        response.append(select_by_probability(probabilities_q1))
        
        # Вопрос 2: одиночный выбор (scale)
        response.append(select_by_probability(scale_probabilities_1))
        
        # Вопрос 3: одиночный выбор (scale)
        response.append(select_by_probability(scale_probabilities_2))
        
        # Вопрос 4: одиночный выбор (scale)
        response.append(select_by_probability(scale_probabilities_3))
        
        # Вопрос 5: одиночный выбор
        response.append(select_by_probability(probabilities_q11))
        
        # Вопрос 6: множественный выбор (probabilities_q2)
        response.append(generate_multiple_choice_response(probabilities_q2))
        
        # Вопрос 7: одиночный выбор (используем q1)
        response.append(select_by_probability(probabilities_q1))
        
        responses.append(response)
    
    # Перемешиваем ответы для случайного порядка
    random.shuffle(responses)
    baker.responses = responses
    
    print("Генерация 150 предопределенных ответов...")
    print(f"✓ Сгенерировано {len(responses)} ответов")
    
    # Проверяем вероятности для одиночных выборов
    single_choice_probs = [
        probabilities_q1,
        scale_probabilities_1,
        scale_probabilities_2,
        scale_probabilities_3,
        probabilities_q11,
        probabilities_q1,  # Вопрос 7
    ]
    
    print("\nПроверка соответствия вероятностям для одиночных выборов:")
    for q_idx, expected_probs in enumerate(single_choice_probs):
        if q_idx == 5:  # Пропускаем вопрос 6 (множественный выбор)
            continue
        counts = [0] * len(expected_probs)
        for resp in responses:
            answer = resp[q_idx if q_idx < 5 else q_idx + 1]  # Учитываем вопрос 6
            if isinstance(answer, int) and 0 <= answer < len(counts):
                counts[answer] += 1
        total = len(responses)
        actual_probs = [count / total for count in counts]
        print(f"Вопрос {q_idx + 1}:")
        for opt_idx, (exp, act) in enumerate(zip(expected_probs, actual_probs)):
            print(f"  Вариант {opt_idx + 1}: ожидалось {exp:.3f}, получено {act:.3f}")
    
    baker.save_responses()
    
    return baker


if __name__ == "__main__":
    # Устанавливаем seed для воспроизводимости
    random.seed(42)
    baker = create_default_responses()

