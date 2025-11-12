"""
Модуль для заполнения Google Forms через браузерную автоматизацию (Selenium)
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from fake_data_generator import FakeDataGenerator
import time
import random


class BrowserFiller:
    """Класс для заполнения формы через браузер (Selenium)"""
    
    def __init__(self, form_url, headless=False):
        """
        Инициализация браузерного filler
        
        Args:
            form_url: URL формы Google Forms
            headless: Запускать браузер в headless режиме (без GUI)
        """
        self.form_url = form_url
        self.headless = headless
        self.driver = None
        self.data_generator = FakeDataGenerator()
    
    def _setup_driver(self):
        """Настройка Chrome WebDriver в инкогнито режиме"""
        chrome_options = Options()
        chrome_options.add_argument('--incognito')  # Инкогнито режим
        chrome_options.add_argument('--disable-blink-features=AutomationControlled')
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        
        if self.headless:
            chrome_options.add_argument('--headless')
        
        # Дополнительные опции для стабильности
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-gpu')
        
        try:
            self.driver = webdriver.Chrome(options=chrome_options)
            self.driver.maximize_window()
            return True
        except Exception as e:
            print(f"Ошибка при создании WebDriver: {e}")
            print("Убедитесь, что ChromeDriver установлен и доступен в PATH")
            return False
    
    def _find_text_inputs(self):
        """Находит все текстовые поля ввода"""
        text_inputs = []
        try:
            # Поиск input полей типа text
            inputs = self.driver.find_elements(By.CSS_SELECTOR, 'input[type="text"]')
            text_inputs.extend(inputs)
            
            # Поиск textarea полей
            textareas = self.driver.find_elements(By.TAG_NAME, 'textarea')
            text_inputs.extend(textareas)
            
            # Поиск input полей без указанного типа (обычно text)
            inputs_no_type = self.driver.find_elements(By.CSS_SELECTOR, 'input:not([type]):not([type="radio"]):not([type="checkbox"])')
            text_inputs.extend(inputs_no_type)
            
        except Exception as e:
            print(f"Ошибка при поиске текстовых полей: {e}")
        
        return text_inputs
    
    def _find_radio_groups(self):
        """Находит все группы radio кнопок (выбор одного варианта)"""
        radio_groups = {}
        try:
            # Находим все radio кнопки разными способами
            # Способ 1: Прямой поиск input[type="radio"]
            radios = self.driver.find_elements(By.CSS_SELECTOR, 'input[type="radio"]')
            
            for radio in radios:
                name = radio.get_attribute('name')
                if name and name.startswith('entry.'):
                    if name not in radio_groups:
                        radio_groups[name] = []
                    radio_groups[name].append(radio)
            
            # Способ 2: Поиск через data-value (для Google Forms)
            # Google Forms часто использует div с data-value вместо прямых radio
            try:
                radio_containers = self.driver.find_elements(By.CSS_SELECTOR, 'div[role="radiogroup"]')
                for container in radio_containers:
                    # Ищем все radio options внутри контейнера
                    options = container.find_elements(By.CSS_SELECTOR, 'div[role="radio"], label[data-value]')
                    if options:
                        # Создаем уникальную группу для этого контейнера
                        group_id = container.get_attribute('data-params') or f"group_{len(radio_groups)}"
                        if group_id not in radio_groups:
                            radio_groups[group_id] = []
                        radio_groups[group_id].extend(options)
            except:
                pass
            
            # Способ 3: Поиск через label элементы, связанные с radio
            try:
                labels = self.driver.find_elements(By.CSS_SELECTOR, 'label[for*="entry"]')
                for label in labels:
                    # Находим связанный radio input
                    radio_id = label.get_attribute('for')
                    if radio_id:
                        try:
                            radio = self.driver.find_element(By.ID, radio_id)
                            if radio.get_attribute('type') == 'radio':
                                name = radio.get_attribute('name')
                                if name and name.startswith('entry.'):
                                    if name not in radio_groups:
                                        radio_groups[name] = []
                                    if radio not in radio_groups[name]:
                                        radio_groups[name].append(radio)
                        except:
                            # Если не нашли по ID, пробуем кликнуть по label
                            pass
            except:
                pass
            
        except Exception as e:
            print(f"Ошибка при поиске radio кнопок: {e}")
        
        return radio_groups
    
    def _find_radio_groups_alternative(self):
        """Альтернативный метод поиска radio групп для Google Forms"""
        radio_groups = {}
        try:
            # Поиск через div[role="radiogroup"] - стандартная структура Google Forms
            radiogroups = self.driver.find_elements(By.CSS_SELECTOR, 'div[role="radiogroup"]')
            
            for idx, radiogroup in enumerate(radiogroups):
                # Ищем все опции внутри группы
                options = radiogroup.find_elements(By.CSS_SELECTOR, 'div[role="radio"]')
                
                if not options:
                    # Пробуем другой селектор
                    options = radiogroup.find_elements(By.CSS_SELECTOR, 'label, div[data-value]')
                
                if options:
                    group_key = f"radiogroup_{idx}"
                    radio_groups[group_key] = options
                    print(f"  Найдена группа {group_key} с {len(options)} опциями")
            
            # Также ищем через свободные div[role="radio"] вне групп
            if not radio_groups:
                free_radios = self.driver.find_elements(By.CSS_SELECTOR, 'div[role="radio"]')
                if free_radios:
                    # Группируем по ближайшему родителю-контейнеру
                    groups_dict = {}
                    for radio in free_radios:
                        try:
                            # Ищем родительский контейнер вопроса
                            parent = radio.find_element(By.XPATH, './ancestor::div[contains(@class, "freebirdFormviewerViewItemsItemItem") or contains(@class, "freebirdFormviewerViewItemsRadioChoice")][1]')
                            parent_id = id(parent)
                            if parent_id not in groups_dict:
                                groups_dict[parent_id] = []
                            groups_dict[parent_id].append(radio)
                        except:
                            # Если не нашли родителя, создаем отдельную группу
                            groups_dict[id(radio)] = [radio]
                    
                    for parent_id, radios in groups_dict.items():
                        group_key = f"free_radio_{len(radio_groups)}"
                        radio_groups[group_key] = radios
                        print(f"  Найдена свободная группа {group_key} с {len(radios)} опциями")
                        
        except Exception as e:
            print(f"Ошибка при альтернативном поиске radio кнопок: {e}")
        
        return radio_groups
    
    def _find_checkboxes(self):
        """Находит все чекбоксы (включая множественный выбор в Google Forms)"""
        checkbox_groups = {}
        try:
            # Способ 1: Прямой поиск input[type="checkbox"]
            checkboxes = self.driver.find_elements(By.CSS_SELECTOR, 'input[type="checkbox"]')
            
            # Группируем по name
            for checkbox in checkboxes:
                name = checkbox.get_attribute('name')
                if name:
                    if name not in checkbox_groups:
                        checkbox_groups[name] = []
                    checkbox_groups[name].append(checkbox)
                else:
                    # Если нет name, создаем отдельную группу
                    group_key = f"checkbox_{len(checkbox_groups)}"
                    checkbox_groups[group_key] = [checkbox]
            
            # Способ 2: Поиск через div[role="checkbox"] (для Google Forms)
            try:
                checkbox_containers = self.driver.find_elements(By.CSS_SELECTOR, 'div[role="checkbox"]')
                if checkbox_containers:
                    # Группируем по родительскому контейнеру
                    groups_dict = {}
                    for checkbox_div in checkbox_containers:
                        try:
                            # Ищем родительский контейнер вопроса
                            parent = checkbox_div.find_element(By.XPATH, './ancestor::div[contains(@class, "freebirdFormviewerViewItemsItemItem") or contains(@class, "freebirdFormviewerViewItemsCheckboxChoice")][1]')
                            parent_id = id(parent)
                            if parent_id not in groups_dict:
                                groups_dict[parent_id] = []
                            groups_dict[parent_id].append(checkbox_div)
                        except:
                            # Если не нашли родителя, создаем отдельную группу
                            groups_dict[id(checkbox_div)] = [checkbox_div]
                    
                    for parent_id, checkboxes_list in groups_dict.items():
                        group_key = f"checkboxgroup_{len(checkbox_groups)}"
                        checkbox_groups[group_key] = checkboxes_list
            except:
                pass
            
            # Способ 3: Поиск через label элементы, связанные с checkbox
            try:
                labels = self.driver.find_elements(By.CSS_SELECTOR, 'label[for*="entry"]')
                for label in labels:
                    checkbox_id = label.get_attribute('for')
                    if checkbox_id:
                        try:
                            checkbox = self.driver.find_element(By.ID, checkbox_id)
                            if checkbox.get_attribute('type') == 'checkbox':
                                name = checkbox.get_attribute('name')
                                if name:
                                    if name not in checkbox_groups:
                                        checkbox_groups[name] = []
                                    if checkbox not in checkbox_groups[name]:
                                        checkbox_groups[name].append(checkbox)
                        except:
                            pass
            except:
                pass
                
        except Exception as e:
            print(f"Ошибка при поиске чекбоксов: {e}")
        
        return checkbox_groups
    
    def _fill_text_field(self, field):
        """Заполняет текстовое поле"""
        try:
            field.clear()
            text = self.data_generator.generate_short_text()
            field.send_keys(text)
            time.sleep(0.2)  # Небольшая задержка для имитации человеческого ввода
            return True
        except Exception as e:
            print(f"Ошибка при заполнении текстового поля: {e}")
            return False
    
    def _fill_textarea(self, field):
        """Заполняет многострочное текстовое поле"""
        try:
            field.clear()
            text = self.data_generator.generate_long_text()
            field.send_keys(text)
            time.sleep(0.3)
            return True
        except Exception as e:
            print(f"Ошибка при заполнении textarea: {e}")
            return False
    
    def _select_radio_option(self, radio_group, option_index=None):
        """
        Выбирает вариант из группы radio кнопок
        
        Args:
            radio_group: Список radio кнопок
            option_index: Индекс выбранного варианта (0-based). Если None, выбирается случайный
        """
        try:
            if not radio_group:
                return False
            
            # Выбираем вариант
            if option_index is not None and 0 <= option_index < len(radio_group):
                selected_radio = radio_group[option_index]
            else:
                # Выбираем случайную radio кнопку из группы
                selected_radio = random.choice(radio_group)
            
            # Прокручиваем к элементу
            self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", selected_radio)
            time.sleep(0.3)
            
            # Пробуем разные способы клика
            clicked = False
            
            # Способ 1: Прямой клик по элементу
            try:
                if selected_radio.is_displayed() and selected_radio.is_enabled():
                    selected_radio.click()
                    clicked = True
            except:
                pass
            
            # Способ 2: JavaScript клик (для скрытых элементов)
            if not clicked:
                try:
                    self.driver.execute_script("arguments[0].click();", selected_radio)
                    clicked = True
                except:
                    pass
            
            # Способ 3: Клик по родительскому элементу (для Google Forms структуры)
            if not clicked:
                try:
                    parent = selected_radio.find_element(By.XPATH, './..')
                    if parent:
                        self.driver.execute_script("arguments[0].click();", parent)
                        clicked = True
                except:
                    pass
            
            # Способ 4: Поиск связанного label и клик по нему
            if not clicked:
                try:
                    # Если это input, ищем связанный label
                    if selected_radio.tag_name == 'input':
                        radio_id = selected_radio.get_attribute('id')
                        if radio_id:
                            label = self.driver.find_element(By.CSS_SELECTOR, f'label[for="{radio_id}"]')
                            if label:
                                self.driver.execute_script("arguments[0].click();", label)
                                clicked = True
                except:
                    pass
            
            # Способ 5: Клик по элементу с data-value (для Google Forms)
            if not clicked:
                try:
                    # Ищем родительский контейнер с data-value
                    element = selected_radio
                    for _ in range(3):  # Проверяем до 3 уровней вверх
                        try:
                            parent = element.find_element(By.XPATH, './..')
                            data_value = parent.get_attribute('data-value')
                            if data_value is not None:
                                self.driver.execute_script("arguments[0].click();", parent)
                                clicked = True
                                break
                            element = parent
                        except:
                            break
                except:
                    pass
            
            if clicked:
                time.sleep(0.3)  # Даем время для обновления UI
                return True
            else:
                print(f"Не удалось кликнуть по radio кнопке")
                return False
                
        except Exception as e:
            print(f"Ошибка при выборе radio опции: {e}")
            return False
    
    def _fill_checkboxes(self, checkboxes, selected_indices=None):
        """
        Заполняет чекбоксы
        
        Args:
            checkboxes: Список чекбоксов
            selected_indices: Список индексов выбранных чекбоксов (0-based). 
                            Если None, выбираются случайные
        """
        try:
            if not checkboxes:
                return False
            
            # Определяем какие чекбоксы выбрать
            if selected_indices is not None:
                # Используем предопределенные индексы
                selected_checkboxes = [checkboxes[i] for i in selected_indices if 0 <= i < len(checkboxes)]
            else:
                # Определяем сколько чекбоксов выбрать (минимум 1, максимум все)
                num_to_select = random.randint(1, len(checkboxes))
                selected_checkboxes = random.sample(checkboxes, num_to_select)
            
            selected_count = 0
            for checkbox in selected_checkboxes:
                # Прокручиваем к элементу
                self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", checkbox)
                time.sleep(0.2)
                
                # Пробуем разные способы клика
                clicked = False
                
                # Способ 1: Проверяем, выбран ли уже
                try:
                    is_selected = False
                    if checkbox.tag_name == 'input':
                        is_selected = checkbox.is_selected()
                    else:
                        # Для div[role="checkbox"] проверяем атрибут aria-checked
                        aria_checked = checkbox.get_attribute('aria-checked')
                        is_selected = aria_checked == 'true'
                    
                    if not is_selected:
                        # Способ 2: Прямой клик
                        try:
                            if checkbox.is_displayed() and checkbox.is_enabled():
                                checkbox.click()
                                clicked = True
                        except:
                            pass
                        
                        # Способ 3: JavaScript клик
                        if not clicked:
                            try:
                                self.driver.execute_script("arguments[0].click();", checkbox)
                                clicked = True
                            except:
                                pass
                        
                        # Способ 4: Клик по родительскому элементу
                        if not clicked:
                            try:
                                parent = checkbox.find_element(By.XPATH, './..')
                                if parent:
                                    self.driver.execute_script("arguments[0].click();", parent)
                                    clicked = True
                            except:
                                pass
                        
                        # Способ 5: Поиск связанного label
                        if not clicked and checkbox.tag_name == 'input':
                            try:
                                checkbox_id = checkbox.get_attribute('id')
                                if checkbox_id:
                                    label = self.driver.find_element(By.CSS_SELECTOR, f'label[for="{checkbox_id}"]')
                                    if label:
                                        self.driver.execute_script("arguments[0].click();", label)
                                        clicked = True
                            except:
                                pass
                        
                        if clicked:
                            selected_count += 1
                            time.sleep(0.2)
                except Exception as e:
                    print(f"  Ошибка при клике по чекбоксу: {e}")
            
            return selected_count > 0
        except Exception as e:
            print(f"Ошибка при заполнении чекбоксов: {e}")
            return False
    
    def fill_form(self, predefined_answers=None):
        """
        Заполняет форму сгенерированными данными
        
        Args:
            predefined_answers: Список предопределенных ответов для каждого вопроса.
                               Для radio - индекс выбранного варианта (int).
                               Для checkbox - список индексов выбранных вариантов (list[int]).
                               Если None, используются случайные ответы.
        """
        if not self._setup_driver():
            return False
        
        try:
            # Открываем форму
            print(f"Открываем форму: {self.form_url}")
            self.driver.get(self.form_url)
            
            # Ждем загрузки формы
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.TAG_NAME, "form"))
            )
            
            time.sleep(2)  # Дополнительное время для полной загрузки
            
            # Текстовые поля не заполняются (по запросу пользователя)
            # # Заполняем текстовые поля
            # print("Заполняем текстовые поля...")
            # text_inputs = self._find_text_inputs()
            # for field in text_inputs:
            #     tag_name = field.tag_name
            #     if tag_name == 'textarea':
            #         self._fill_textarea(field)
            #     else:
            #         self._fill_text_field(field)
            
            # Заполняем radio кнопки (выбор одного варианта)
            print("Заполняем поля выбора...")
            radio_groups = self._find_radio_groups()
            
            if not radio_groups:
                # Альтернативный поиск для Google Forms
                print("Пробуем альтернативный метод поиска radio кнопок...")
                radio_groups = self._find_radio_groups_alternative()
            
            # Преобразуем radio_groups в список для упорядоченного доступа
            radio_groups_list = list(radio_groups.items()) if radio_groups else []
            
            if radio_groups_list:
                print(f"Найдено групп radio кнопок: {len(radio_groups_list)}")
                for question_idx, (group_name, radio_group) in enumerate(radio_groups_list):
                    # Используем предопределенный ответ, если есть
                    option_index = None
                    if predefined_answers and question_idx < len(predefined_answers):
                        answer = predefined_answers[question_idx]
                        if isinstance(answer, int):
                            option_index = answer
                    
                    if self._select_radio_option(radio_group, option_index):
                        if option_index is not None:
                            print(f"  ✓ Выбран вариант {option_index + 1} в группе {group_name}")
                        else:
                            print(f"  ✓ Выбран вариант в группе {group_name}")
                    else:
                        print(f"  ✗ Не удалось выбрать вариант в группе {group_name}")
            else:
                print("  ⚠ Radio кнопки не найдены")
            
            # Заполняем чекбоксы (множественный выбор)
            print("Заполняем чекбоксы (множественный выбор)...")
            checkbox_groups = self._find_checkboxes()
            
            # Преобразуем checkbox_groups в список для упорядоченного доступа
            checkbox_groups_list = list(checkbox_groups.items()) if checkbox_groups else []
            
            if checkbox_groups_list:
                print(f"Найдено групп чекбоксов: {len(checkbox_groups_list)}")
                for question_idx, (group_name, group_checkboxes) in enumerate(checkbox_groups_list):
                    # Используем предопределенный ответ, если есть
                    selected_indices = None
                    if predefined_answers:
                        # Смещаем индекс с учетом radio вопросов
                        answer_idx = len(radio_groups_list) + question_idx
                        if answer_idx < len(predefined_answers):
                            answer = predefined_answers[answer_idx]
                            if isinstance(answer, list):
                                selected_indices = answer
                            elif isinstance(answer, int):
                                # Если один индекс, создаем список
                                selected_indices = [answer]
                    
                    if self._fill_checkboxes(group_checkboxes, selected_indices):
                        if selected_indices is not None:
                            print(f"  ✓ Выбраны варианты {[i+1 for i in selected_indices]} в группе {group_name}")
                        else:
                            print(f"  ✓ Выбрано несколько вариантов в группе {group_name}")
                    else:
                        print(f"  ✗ Не удалось выбрать варианты в группе {group_name}")
            else:
                print("  ⚠ Чекбоксы не найдены")
            
            print("Форма заполнена!")
            return True
            
        except TimeoutException:
            print("Таймаут при загрузке формы")
            return False
        except Exception as e:
            print(f"Ошибка при заполнении формы: {e}")
            return False
    
    def submit_form(self):
        """Отправляет заполненную форму"""
        try:
            # Ищем кнопку отправки
            submit_button = None
            
            # Пробуем разные селекторы для кнопки отправки
            selectors = [
                'div[role="button"]:contains("Отправить")',
                'button[type="submit"]',
                'input[type="submit"]',
                'div[jsname="M2UYVd"]',  # Стандартный селектор кнопки Google Forms
                'span:contains("Отправить")',
            ]
            
            # Простой поиск по тексту
            try:
                submit_button = WebDriverWait(self.driver, 5).until(
                    EC.element_to_be_clickable((By.XPATH, "//span[contains(text(), 'Отправить') or contains(text(), 'Submit')]"))
                )
            except:
                # Пробуем найти по role="button"
                buttons = self.driver.find_elements(By.CSS_SELECTOR, 'div[role="button"]')
                for button in buttons:
                    if 'Отправить' in button.text or 'Submit' in button.text:
                        submit_button = button
                        break
            
            if submit_button:
                # Прокручиваем к кнопке
                self.driver.execute_script("arguments[0].scrollIntoView(true);", submit_button)
                time.sleep(0.5)
                
                # Кликаем на кнопку
                submit_button.click()
                time.sleep(2)  # Ждем отправки
                
                print("Форма отправлена!")
                return True
            else:
                print("Не удалось найти кнопку отправки")
                return False
                
        except Exception as e:
            print(f"Ошибка при отправке формы: {e}")
            return False
    
    def fill_and_submit(self, predefined_answers=None):
        """
        Заполняет и отправляет форму
        
        Args:
            predefined_answers: Список предопределенных ответов для каждого вопроса
        """
        if self.fill_form(predefined_answers):
            return self.submit_form()
        return False
    
    def generate_test_data(self):
        """
        Заполняет форму в тестовом режиме (без отправки)
        Открывает браузер, заполняет форму, но не нажимает кнопку отправки
        
        Returns:
            True если успешно заполнено, False в противном случае
        """
        print("\n" + "=" * 60)
        print("ТЕСТОВЫЙ РЕЖИМ - ЗАПОЛНЕНИЕ БЕЗ ОТПРАВКИ")
        print("=" * 60)
        print("Форма будет заполнена, но НЕ отправлена")
        print("Браузер останется открытым для просмотра результата")
        print("=" * 60)
        
        # Заполняем форму как обычно, но не отправляем
        if self.fill_form():
            print("\n✓ Форма успешно заполнена!")
            print("⚠ Кнопка отправки НЕ была нажата (тестовый режим)")
            return True
        else:
            print("\n✗ Ошибка при заполнении формы")
            return False
    
    def close(self):
        """Закрывает браузер"""
        if self.driver:
            self.driver.quit()
            print("Браузер закрыт")

