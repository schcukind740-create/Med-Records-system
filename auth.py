import hashlib
import os
import json
from datetime import datetime
from uuid import uuid4


class MedicalRecordSystem:
    def __init__(self):
        self.users = {}
        self.records = {}
        self.current_user = None
        self.current_role = None

        # Загружаем данные
        self.load_data()

        # Создаем админа по умолчанию если его нет
        if "admin" not in self.users:
            self.create_default_admin()
            self.save_data()

    def load_data(self):
        """Загрузка данных из файлов"""
        # Загружаем пользователей
        if os.path.exists("users.json"):
            try:
                with open("users.json", 'r', encoding='utf-8') as f:
                    self.users = json.load(f)
            except:
                self.users = {}
        else:
            self.users = {}

        # Загружаем медицинские карты
        if os.path.exists("medical_records.json"):
            try:
                with open("medical_records.json", 'r', encoding='utf-8') as f:
                    self.records = json.load(f)
            except:
                self.records = {}
        else:
            self.records = {}

        print(f"Загружено: {len(self.users)} пользователей, {len(self.records)} мед. карт")

    def save_data(self):
        """Сохранение данных в файлы"""
        # Сохраняем пользователей
        with open("users.json", 'w', encoding='utf-8') as f:
            json.dump(self.users, f, ensure_ascii=False, indent=2)

        # Сохраняем медицинские карты
        with open("medical_records.json", 'w', encoding='utf-8') as f:
            json.dump(self.records, f, ensure_ascii=False, indent=2)

    def create_default_admin(self):
        """Создание администратора по умолчанию"""
        self.users["admin"] = {
            'password': self.hash_password("admin123"),
            'role': 'admin',
            'full_name': 'Системный администратор',
            'created_at': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'last_login': None
        }
        print("Создан пользователь admin с паролем admin123")

    def hash_password(self, password):
        """Хэширование пароля"""
        salt = "med_system_salt_2024"
        return hashlib.sha256(f"{password}{salt}".encode()).hexdigest()

    def generate_patient_id(self):
        """Генерация уникального ID пациента"""
        return str(uuid4())[:8]

    def register(self, username, password, full_name, role='patient'):
        """Регистрация нового пользователя"""
        if username in self.users:
            print(f"Пользователь '{username}' уже существует!")
            return False

        if role not in ['patient', 'doctor', 'nurse']:
            role = 'patient'

        # Создаем пользователя
        self.users[username] = {
            'password': self.hash_password(password),
            'role': role,
            'full_name': full_name,
            'created_at': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'last_login': None
        }

        # Если это пациент - создаем пустую медицинскую карту
        if role == 'patient':
            patient_id = self.generate_patient_id()
            self.records[patient_id] = {
                'username': username,
                'full_name': full_name,
                'personal_info': {
                    'birth_date': '',
                    'gender': '',
                    'address': '',
                    'phone': '',
                    'blood_type': ''
                },
                'medical_history': [],
                'allergies': [],
                'medications': [],
                'appointments': [],
                'created_at': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                'updated_at': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            print(f"Создана медицинская карта (ID: {patient_id})")

        # Сохраняем данные
        self.save_data()

        print(f"Пользователь '{full_name}' успешно зарегистрирован как {role}!")
        return True

    def login(self, username, password):
        """Вход в систему"""
        if username not in self.users:
            print(f"Пользователь '{username}' не найден!")
            return False

        stored_hash = self.users[username]['password']
        input_hash = self.hash_password(password)

        if stored_hash == input_hash:
            # Обновляем время последнего входа
            self.users[username]['last_login'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            self.current_user = username
            self.current_role = self.users[username]['role']

            # Сохраняем обновленные данные
            self.save_data()

            print(f"Вход выполнен! Добро пожаловать, {self.users[username]['full_name']}!")
            print(f"Роль: {self.current_role}")
            return True
        else:
            print("Неверный пароль!")
            return False

    def logout(self):
        """Выход из системы"""
        if self.current_user:
            print(f"До свидания, {self.current_user}!")
            self.current_user = None
            self.current_role = None
        else:
            print("ℹВы не авторизованы.")

    def get_patient_record(self, username=None):
        """Получение медицинской карты пациента"""
        if not username:
            username = self.current_user

        if not username:
            return None, None

        # Ищем карту пациента по username
        for record_id, record in self.records.items():
            if record['username'] == username:
                return record_id, record

        return None, None

    def view_my_record(self):
        """Просмотр собственной медицинской карты (для пациентов)"""
        if not self.current_user or self.current_role != 'patient':
            print("Эта функция доступна только пациентам!")
            return

        record_id, record = self.get_patient_record()

        if not record:
            print("Медицинская карта не найдена!")
            return

        self.display_record(record_id, record)

    def display_record(self, record_id, record):
        """Отображение медицинской карты"""
        print("\n" + "=" * 60)
        print(f"МЕДИЦИНСКАЯ КАРТА (ID: {record_id})")
        print("=" * 60)
        print(f"Пациент: {record['full_name']}")
        print(f"Создана: {record['created_at']}")
        print(f"Обновлена: {record['updated_at']}")

        print("\nЛИЧНАЯ ИНФОРМАЦИЯ:")
        pi = record['personal_info']
        print(f"   Дата рождения: {pi['birth_date'] or 'Не указана'}")
        print(f"   Пол: {pi['gender'] or 'Не указан'}")
        print(f"   Адрес: {pi['address'] or 'Не указан'}")
        print(f"   Телефон: {pi['phone'] or 'Не указан'}")
        print(f"   Группа крови: {pi['blood_type'] or 'Не указана'}")

        print("\nАЛЛЕРГИИ:")
        if record['allergies']:
            for i, allergy in enumerate(record['allergies'], 1):
                print(f"   {i}. {allergy}")
        else:
            print("   Нет записей")

        print("\nПРИНИМАЕМЫЕ ЛЕКАРСТВА:")
        if record['medications']:
            for i, med in enumerate(record['medications'], 1):
                print(f"   {i}. {med}")
        else:
            print("   Нет записей")

        print("\nМЕДИЦИНСКАЯ ИСТОРИЯ:")
        if record['medical_history']:
            for i, entry in enumerate(record['medical_history'], 1):
                print(f"   {i}. [{entry['date']}] {entry['doctor']}: {entry['diagnosis']}")
                print(f"      Лечение: {entry['treatment']}")
        else:
            print("   Нет записей")

        print("\nПРЕДСТОЯЩИЕ ПРИЕМЫ:")
        if record['appointments']:
            for i, appt in enumerate(record['appointments'], 1):
                print(f"   {i}. {appt['date']} - {appt['doctor']}: {appt['reason']}")
        else:
            print("   Нет записей")

    def find_patient_by_name(self, name):
        """Поиск пациента по имени"""
        results = []
        for record_id, record in self.records.items():
            if name.lower() in record['full_name'].lower():
                results.append((record_id, record))
        return results

    def view_all_patients(self):
        """Просмотр всех пациентов (для админа и медперсонала)"""
        if self.current_role not in ['admin', 'doctor', 'nurse']:
            print("Доступ запрещен!")
            return

        print("\nСПИСОК ПАЦИЕНТОВ:")
        print("-" * 50)
        for record_id, record in self.records.items():
            print(f"ID: {record_id}")
            print(f"  Пациент: {record['full_name']}")
            print(f"  Последнее обновление: {record['updated_at']}")
            print(f"  Записей в истории: {len(record['medical_history'])}")
            print("-" * 30)

    def update_patient_info(self, record_id):
        """Обновление информации пациента (для админа и медперсонала)"""
        if self.current_role not in ['admin', 'doctor', 'nurse']:
            print("Доступ запрещен!")
            return

        if record_id not in self.records:
            print("Карта не найдена!")
            return

        record = self.records[record_id]

        print(f"\nРедактирование карты: {record['full_name']}")

        # Обновление личной информации
        print("\nЛичная информация:")
        pi = record['personal_info']
        pi['birth_date'] = input(f"Дата рождения [{pi['birth_date']}]: ") or pi['birth_date']
        pi['gender'] = input(f"Пол [{pi['gender']}]: ") or pi['gender']
        pi['address'] = input(f"Адрес [{pi['address']}]: ") or pi['address']
        pi['phone'] = input(f"Телефон [{pi['phone']}]: ") or pi['phone']
        pi['blood_type'] = input(f"Группа крови [{pi['blood_type']}]: ") or pi['blood_type']

        # Управление аллергиями
        print("\nУправление аллергиями:")
        print("   Текущие аллергии:", ", ".join(record['allergies']) if record['allergies'] else "нет")
        action = input("   Добавить аллергию (д) / Удалить аллергию (у) / Пропустить (Enter): ")
        if action.lower() == 'д':
            allergy = input("   Введите аллергию: ")
            if allergy and allergy not in record['allergies']:
                record['allergies'].append(allergy)
        elif action.lower() == 'у' and record['allergies']:
            for i, a in enumerate(record['allergies'], 1):
                print(f"   {i}. {a}")
            try:
                idx = int(input("   Номер для удаления: ")) - 1
                if 0 <= idx < len(record['allergies']):
                    record['allergies'].pop(idx)
            except:
                pass

        # Управление лекарствами
        print("\nУправление лекарствами:")
        print("   Текущие лекарства:", ", ".join(record['medications']) if record['medications'] else "нет")
        action = input("   Добавить лекарство (д) / Удалить лекарство (у) / Пропустить (Enter): ")
        if action.lower() == 'д':
            med = input("   Введите лекарство: ")
            if med and med not in record['medications']:
                record['medications'].append(med)
        elif action.lower() == 'у' and record['medications']:
            for i, m in enumerate(record['medications'], 1):
                print(f"   {i}. {m}")
            try:
                idx = int(input("   Номер для удаления: ")) - 1
                if 0 <= idx < len(record['medications']):
                    record['medications'].pop(idx)
            except:
                pass

        # Добавление записи в историю болезни
        print("\nДобавление записи в историю болезни:")
        add_history = input("   Добавить запись? (д/н): ")
        if add_history.lower() == 'д':
            diagnosis = input("   Диагноз: ")
            treatment = input("   Лечение: ")
            doctor = input("   Врач: ") or self.current_user

            record['medical_history'].append({
                'date': datetime.now().strftime("%Y-%m-%d"),
                'doctor': doctor,
                'diagnosis': diagnosis,
                'treatment': treatment
            })

        # Добавление приема
        print("\nДобавление приема:")
        add_appt = input("   Добавить прием? (д/н): ")
        if add_appt.lower() == 'д':
            date = input("   Дата приема (ГГГГ-ММ-ДД): ")
            reason = input("   Причина приема: ")
            doctor = input("   Врач: ") or self.current_user

            record['appointments'].append({
                'date': date,
                'doctor': doctor,
                'reason': reason
            })

        # Обновление времени
        record['updated_at'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # Сохраняем изменения
        self.save_data()
        print("Карта обновлена!")

    def add_medical_record(self, username, full_name):
        """Добавление новой медицинской карты (только для админа)"""
        if self.current_role != 'admin':
            print("Только администратор может создавать карты!")
            return

        # Проверяем, есть ли уже карта у пользователя
        for record_id, record in self.records.items():
            if record['username'] == username:
                print(f"У пользователя {username} уже есть медицинская карта!")
                return

        patient_id = self.generate_patient_id()
        self.records[patient_id] = {
            'username': username,
            'full_name': full_name,
            'personal_info': {
                'birth_date': '',
                'gender': '',
                'address': '',
                'phone': '',
                'blood_type': ''
            },
            'medical_history': [],
            'allergies': [],
            'medications': [],
            'appointments': [],
            'created_at': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'updated_at': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }

        # Сохраняем изменения
        self.save_data()
        print(f"Создана медицинская карта (ID: {patient_id}) для {full_name}")

    def delete_medical_record(self, record_id):
        """Удаление медицинской карты (только для админа)"""
        if self.current_role != 'admin':
            print("Только администратор может удалять карты!")
            return

        if record_id in self.records:
            patient_name = self.records[record_id]['full_name']
            del self.records[record_id]
            self.save_data()
            print(f"Медицинская карта {record_id} пациента {patient_name} удалена!")
        else:
            print("Карта не найдена!")

    def list_users(self):
        """Список всех пользователей (только для админа)"""
        if self.current_role != 'admin':
            print("Доступно только для администратора!")
            return

        print("\n👥 СПИСОК ПОЛЬЗОВАТЕЛЕЙ:")
        print("-" * 70)
        for username, data in self.users.items():
            role_icon = "👑" if data['role'] == 'admin' else "👤"
            print(f"{role_icon} {username}: {data['full_name']} ({data['role']})")
            print(f"   Создан: {data['created_at']}, Последний вход: {data['last_login']}")
            print("-" * 30)

    def change_password(self):
        """Смена пароля текущего пользователя"""
        if not self.current_user:
            print("Вы не авторизованы!")
            return

        old_password = input("Введите старый пароль: ")
        new_password = input("Введите новый пароль: ")
        confirm_password = input("Повторите новый пароль: ")

        if new_password != confirm_password:
            print("Пароли не совпадают!")
            return

        stored_hash = self.users[self.current_user]['password']
        input_hash = self.hash_password(old_password)

        if stored_hash == input_hash:
            self.users[self.current_user]['password'] = self.hash_password(new_password)
            self.save_data()
            print("Пароль успешно изменен!")
        else:
            print("Неверный старый пароль!")


def main_menu():
    system = MedicalRecordSystem()

    while True:
        print("\n" + "=" * 60)
        print("СИСТЕМА МЕДИЦИНСКИХ КАРТ")
        print("=" * 60)

        if system.current_user:
            print(f"Пользователь: {system.current_user} ({system.current_role})")
            print("=" * 40)

            # МЕНЮ ДЛЯ ВСЕХ АВТОРИЗОВАННЫХ
            print("1. Просмотреть мою мед. карту (для пациентов)")
            print("2. Сменить пароль")
            print("3. Выйти из системы")

            # ДОПОЛНИТЕЛЬНЫЕ ФУНКЦИИ ДЛЯ МЕДПЕРСОНАЛА И АДМИНА
            if system.current_role in ['admin', 'doctor', 'nurse']:
                print("4. Просмотреть всех пациентов")
                print("5. Найти пациента")
                print("6. Редактировать мед. карту")

            # ФУНКЦИИ ТОЛЬКО ДЛЯ АДМИНА
            if system.current_role == 'admin':
                print("7. Список пользователей")
                print("8. Создать мед. карту")
                print("9. Удалить мед. карту")
                print("10. Зарегистрировать нового пользователя")

            print("0. Выход из программы")
        else:
            print("1. Войти в систему")
            print("2. Зарегистрироваться (пациент)")
            print("0. Выход из программы")

        choice = input("\nВыберите действие: ")

        try:
            if system.current_user:
                # ДЕЙСТВИЯ ДЛЯ АВТОРИЗОВАННЫХ
                if choice == "1":
                    system.view_my_record()

                elif choice == "2":
                    system.change_password()

                elif choice == "3":
                    system.logout()

                elif choice == "4" and system.current_role in ['admin', 'doctor', 'nurse']:
                    system.view_all_patients()

                elif choice == "5" and system.current_role in ['admin', 'doctor', 'nurse']:
                    name = input("Введите имя пациента: ")
                    results = system.find_patient_by_name(name)
                    if results:
                        print(f"\nНайдено {len(results)} пациентов:")
                        for i, (record_id, record) in enumerate(results, 1):
                            print(f"{i}. {record['full_name']} (ID: {record_id})")

                        if input("\nПоказать детали? (д/н): ").lower() == 'д':
                            for record_id, record in results:
                                system.display_record(record_id, record)
                    else:
                        print("Пациенты не найдены")

                elif choice == "6" and system.current_role in ['admin', 'doctor', 'nurse']:
                    system.view_all_patients()
                    record_id = input("\nВведите ID карты для редактирования: ")
                    system.update_patient_info(record_id)

                elif choice == "7" and system.current_role == 'admin':
                    system.list_users()

                elif choice == "8" and system.current_role == 'admin':
                    username = input("Введите логин пользователя: ")
                    full_name = input("Введите полное имя: ")
                    system.add_medical_record(username, full_name)

                elif choice == "9" and system.current_role == 'admin':
                    system.view_all_patients()
                    record_id = input("\nВведите ID карты для удаления: ")
                    confirm = input(f"Удалить карту {record_id}? (д/н): ")
                    if confirm.lower() == 'д':
                        system.delete_medical_record(record_id)

                elif choice == "10" and system.current_role == 'admin':
                    username = input("Введите логин: ")
                    password = input("Введите пароль: ")
                    full_name = input("Введите полное имя: ")
                    print("Роли: patient (пациент), doctor (врач), nurse (медсестра)")
                    role = input("Введите роль [patient]: ") or "patient"
                    system.register(username, password, full_name, role)

                elif choice == "0":
                    print("До свидания!")
                    break

                else:
                    print("Неверный выбор или недостаточно прав!")

            else:
                # ДЕЙСТВИЯ ДЛЯ НЕАВТОРИЗОВАННЫХ
                if choice == "1":
                    username = input("Введите имя пользователя: ")
                    password = input("Введите пароль: ")
                    system.login(username, password)

                elif choice == "2":
                    username = input("Введите логин: ")
                    password = input("Введите пароль: ")
                    full_name = input("Введите ваше полное имя: ")
                    system.register(username, password, full_name, 'patient')

                elif choice == "0":
                    print("До свидания!")
                    break

                else:
                    print("Неверный выбор!")

        except Exception as e:
            print(f"Произошла ошибка: {e}")
            import traceback
            traceback.print_exc()


def test_system():
    """Тестовая функция для проверки работы системы"""
    print("ТЕСТИРОВАНИЕ СИСТЕМЫ")
    print("=" * 60)

    # Создаем систему
    system = MedicalRecordSystem()

    # Тест 1: Вход админа
    print("\nТест 1: Вход администратора")
    system.login("admin", "admin123")

    # Тест 2: Регистрация пациента
    print("\nТест 2: Регистрация пациента")
    system.register("test_patient", "test123", "Тестовый Пациент", "patient")

    # Тест 3: Выход и вход как пациент
    print("\nТест 3: Вход пациента")
    system.logout()
    system.login("test_patient", "test123")

    # Тест 4: Просмотр карты пациента
    print("\nТест 4: Просмотр мед. карты")
    system.view_my_record()

    # Тест 5: Вход как админ и редактирование
    print("\nТест 5: Админ редактирует карту")
    system.logout()
    system.login("admin", "admin123")

    # Находим ID карты пациента
    record_id = None
    for rid, record in system.records.items():
        if record['username'] == "test_patient":
            record_id = rid
            break

    if record_id:
        print(f"Редактирование карты ID: {record_id}")
        # Симулируем ввод данных
        print("(В демо-режиме пропускаем ввод)")
    else:
        print("Карта пациента не найдена")

    print("\nТестирование завершено!")
    print("=" * 60)


if __name__ == "__main__":
    # Запускаем основное меню
    main_menu()

    # Для тестирования можно запустить:
    # test_system()