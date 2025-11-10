"""
Завдання 4
---------
Опис: Консольний бот-помічник з обробкою помилок за допомогою декораторів.

Тема: Функціональне програмування та вбудовані модулі Python
Концепції: Декоратори, Обробка помилок, Командний інтерфейс
"""

import pickle
from collections import UserDict
from datetime import datetime, timedelta
from pathlib import Path
from typing import Callable, List, Optional


class Field:
    def __init__(self, value):
        self.value = value

    def __str__(self):
        return str(self.value)


class Name(Field):
    # реалізація класу
    pass


class Phone(Field):
    # реалізація класу
    def __init__(self, value):
        if not self._is_valid(value):
            raise ValueError("Phone number must be 10 digits")
        super().__init__(value)
    
    @staticmethod
    def _is_valid(value):
        """Validate phone number - must be exactly 10 digits"""
        return isinstance(value, str) and value.isdigit() and len(value) == 10


class Birthday(Field):
    def __init__(self, value):
        try:
            # Перевірка коректності даних та перетворення рядка на об'єкт datetime
            datetime.strptime(value, "%d.%m.%Y")
        except ValueError:
            raise ValueError("Invalid date format. Use DD.MM.YYYY")
        super().__init__(value)


class Record:
    def __init__(self, name):
        self.name = Name(name)
        self.phones = []
        self.birthday = None

    def add_phone(self, phone):
        """Add a phone number to the record"""
        self.phones.append(Phone(phone))

    def remove_phone(self, phone):
        """Remove a phone number from the record"""
        phone_to_remove = self.find_phone(phone)
        if phone_to_remove:
            self.phones.remove(phone_to_remove)

    def edit_phone(self, old_phone, new_phone):
        """Edit an existing phone number"""
        phone_to_edit = self.find_phone(old_phone)
        if phone_to_edit:
            self.phones.remove(phone_to_edit)
            self.phones.append(Phone(new_phone))

    def find_phone(self, phone):
        """Find a phone number in the record"""
        for p in self.phones:
            if p.value == phone:
                return p
        return None

    def add_birthday(self, birthday):
        """Add a birthday to the record"""
        self.birthday = Birthday(birthday)

    def __str__(self):
        return f"Contact name: {self.name.value}, phones: {'; '.join(p.value for p in self.phones)}"


class AddressBook(UserDict):
    def add_record(self, record):
        """Add a record to the address book"""
        self.data[record.name.value] = record

    def find(self, name):
        """Find a record by name"""
        return self.data.get(name)

    def delete(self, name):
        """Delete a record by name"""
        if name in self.data:
            del self.data[name]

    def get_upcoming_birthdays(self):
        """
        Повертає список користувачів, яких потрібно привітати по днях на наступному тижні.
        
        Returns:
            Список словників з ім'ям користувача та датою привітання
        """
        today = datetime.now().date()
        next_week = today + timedelta(days=7)
        upcoming_birthdays = []
        
        for name, record in self.data.items():
            if record.birthday:
                # Парсимо дату народження
                birth_date = datetime.strptime(record.birthday.value, "%d.%m.%Y").date()
                
                # Обчислюємо дату народження на цей рік
                birthday_this_year = birth_date.replace(year=today.year)
                
                # Якщо день народження вже минув цього року, беремо наступний рік
                if birthday_this_year < today:
                    birthday_this_year = birth_date.replace(year=today.year + 1)
                
                # Перевіряємо, чи день народження в межах наступного тижня
                if today <= birthday_this_year <= next_week:
                    # Обчислюємо дату привітання
                    congratulation_date = birthday_this_year
                    
                    # Якщо день народження випадає на вихідний (субота=5, неділя=6),
                    # переносимо привітання на наступний понеділок
                    birthday_weekday = birthday_this_year.weekday()
                    if birthday_weekday >= 5:  # Субота або неділя
                        days_to_add = 7 - birthday_weekday  # 2 для суботи, 1 для неділі
                        congratulation_date = birthday_this_year + timedelta(days=days_to_add)
                    
                    upcoming_birthdays.append({
                        "name": name,
                        "congratulation_date": congratulation_date.strftime("%Y-%m-%d")
                    })
        
        return upcoming_birthdays


STORAGE_PATH = Path("addressbook.pkl")


def save_data(book: AddressBook, filename: Optional[Path] = None) -> None:
    """
    Зберігає адресну книгу у файл за допомогою pickle.
    """
    filepath = Path(filename) if filename else STORAGE_PATH
    with filepath.open("wb") as fh:
        pickle.dump(book, fh)


def load_data(filename: Optional[Path] = None) -> AddressBook:
    """
    Завантажує адресну книгу з файлу. Повертає порожню AddressBook, якщо файл відсутній.
    """
    filepath = Path(filename) if filename else STORAGE_PATH
    if not filepath.exists():
        return AddressBook()
    with filepath.open("rb") as fh:
        data = pickle.load(fh)
    if not isinstance(data, AddressBook):
        raise ValueError("Loaded data is not a valid AddressBook.")
    return data


def input_error(func: Callable) -> Callable:
    """
    Декоратор для обробки помилок введення користувача.
    
    Обробляє винятки KeyError, ValueError, IndexError та повертає
    відповідні повідомлення користувачеві без завершення програми.
    
    Args:
        func: Функція-обробник команди
        
    Returns:
        Обгорнута функція з обробкою помилок
    """
    def inner(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except KeyError as e:
            return f"❌ Contact not found: {str(e)}"
        except ValueError as e:
            error_msg = str(e)
            if "Invalid date format" in error_msg or "DD.MM.YYYY" in error_msg:
                return f"❌ {error_msg}"
            elif "10 digits" in error_msg:
                return f"❌ Phone number must be exactly 10 digits."
            else:
                return f"❌ Invalid input: {error_msg}"
        except IndexError:
            return "❌ Enter the argument for the command"
        except Exception as e:
            return f"❌ Error: {str(e)}"
    
    return inner


def parse_input(user_input: str):
    """
    Парсить введення користувача на команду та аргументи.
    
    Args:
        user_input: Рядок введення користувача
        
    Returns:
        tuple: (команда, *args) - команда та аргументи як окремі елементи
    """
    parts = user_input.strip().split()
    if not parts:
        return ("",)
    command = parts[0].lower()
    args = parts[1:] if len(parts) > 1 else []
    return (command, *args)


@input_error
def add_contact(args: List[str], book: AddressBook) -> str:
    """
    Додає новий контакт з іменем та телефонним номером, або телефонний номер до контакту який вже існує.
    
    Args:
        args: Список аргументів [ім'я, телефон]
        book: Адресна книга
        
    Returns:
        Повідомлення про успішне додавання
        
    Raises:
        ValueError: Якщо недостатньо аргументів
    """
    name, phone, *_ = args
    record = book.find(name)
    message = "Contact updated."
    if record is None:
        record = Record(name)
        book.add_record(record)
        message = "Contact added."
    if phone:
        record.add_phone(phone)
    save_data(book)
    return message


@input_error
def change_contact(args: List[str], book: AddressBook) -> str:
    """
    Змінює номер телефону існуючого контакту.
    
    Args:
        args: Список аргументів [ім'я, старий_телефон, новий_телефон]
        book: Адресна книга
        
    Returns:
        Повідомлення про успішну зміну
        
    Raises:
        ValueError: Якщо недостатньо аргументів
        KeyError: Якщо контакт не знайдено
    """
    if len(args) < 3:
        raise ValueError("Not enough arguments. Need: name, old_phone, new_phone")
    
    name, old_phone, new_phone = args[0], args[1], args[2]
    
    record = book.find(name)
    if not record:
        raise KeyError(f"Contact '{name}' not found")
    
    record.edit_phone(old_phone, new_phone)
    save_data(book)
    return f"✅ Contact updated: {name} - {old_phone} → {new_phone}"


@input_error
def show_phone(args: List[str], book: AddressBook) -> str:
    """
    Показує номер телефону контакту.
    
    Args:
        args: Список аргументів [ім'я]
        book: Адресна книга
        
    Returns:
        Номер телефону контакту
        
    Raises:
        IndexError: Якщо не вказано ім'я
        KeyError: Якщо контакт не знайдено
    """
    if len(args) == 0:
        raise IndexError("Name is required")
    
    name = args[0]
    
    record = book.find(name)
    if not record:
        raise KeyError(f"Contact '{name}' not found")
    
    phones_str = '; '.join(p.value for p in record.phones)
    return f"📞 {name}: {phones_str}"


@input_error
def show_all(args: List[str], book: AddressBook) -> str:
    """
    Показує всі контакти.
    
    Args:
        args: Список аргументів (не використовується)
        book: Адресна книга
        
    Returns:
        Список всіх контактів або повідомлення про пустий список
    """
    if not book:
        return "📋 No contacts saved yet."
    
    result = "📋 All contacts:\n"
    result += "-" * 50 + "\n"
    for name, record in book.items():
        phones_str = '; '.join(p.value for p in record.phones)
        result += f"  {name}: {phones_str}\n"
    return result.strip()


@input_error
def add_birthday(args: List[str], book: AddressBook) -> str:
    """
    Додає дату народження для вказаного контакту.
    
    Args:
        args: Список аргументів [ім'я, дата_народження]
        book: Адресна книга
        
    Returns:
        Повідомлення про успішне додавання
        
    Raises:
        ValueError: Якщо недостатньо аргументів або невірний формат дати
        KeyError: Якщо контакт не знайдено
    """
    if len(args) < 2:
        raise ValueError("Not enough arguments. Need: name, birthday (DD.MM.YYYY)")
    
    name, birthday = args[0], args[1]
    
    record = book.find(name)
    if not record:
        raise KeyError(f"Contact '{name}' not found")
    
    record.add_birthday(birthday)
    save_data(book)
    return f"✅ Birthday added for {name}: {birthday}"


@input_error
def show_birthday(args: List[str], book: AddressBook) -> str:
    """
    Показує дату народження для вказаного контакту.
    
    Args:
        args: Список аргументів [ім'я]
        book: Адресна книга
        
    Returns:
        Дата народження контакту або повідомлення про відсутність
        
    Raises:
        IndexError: Якщо не вказано ім'я
        KeyError: Якщо контакт не знайдено
    """
    if len(args) == 0:
        raise IndexError("Name is required")
    
    name = args[0]
    
    record = book.find(name)
    if not record:
        raise KeyError(f"Contact '{name}' not found")
    
    if record.birthday:
        return f"🎂 {name}'s birthday: {record.birthday.value}"
    else:
        return f"❌ Birthday not set for {name}"


@input_error
def birthdays(args: List[str], book: AddressBook) -> str:
    """
    Показує дні народження, які відбудуться протягом наступного тижня.
    
    Args:
        args: Список аргументів (не використовується)
        book: Адресна книга
        
    Returns:
        Список користувачів з днями народження на наступному тижні
    """
    upcoming = book.get_upcoming_birthdays()
    
    if not upcoming:
        return "📅 No upcoming birthdays in the next week."
    
    result = "📅 Upcoming birthdays in the next week:\n"
    result += "-" * 50 + "\n"
    for item in upcoming:
        result += f"  {item['name']}: {item['congratulation_date']}\n"
    return result.strip()


def main():
    """
    Головна функція бота - запускає цикл обробки команд.
    """
    book = load_data()

    print("Welcome to the assistant bot!")

    try:
        while True:
            user_input = input("Enter a command: ").strip()

            if not user_input:
                continue

            command, *args = parse_input(user_input)

            if command in ["close", "exit"]:
                print("Good bye!")
                break

            elif command == "hello":
                print("How can I help you?")

            elif command == "add":
                print(add_contact(args, book))

            elif command == "change":
                print(change_contact(args, book))

            elif command == "phone":
                print(show_phone(args, book))

            elif command == "all":
                print(show_all(args, book))

            elif command == "add-birthday":
                print(add_birthday(args, book))

            elif command == "show-birthday":
                print(show_birthday(args, book))

            elif command == "birthdays":
                print(birthdays(args, book))

            else:
                print("Invalid command.")
    except (KeyboardInterrupt, EOFError):
        print("\nGood bye!")
    finally:
        save_data(book)


if __name__ == "__main__":
    main()

