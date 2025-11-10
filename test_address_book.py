#!/usr/bin/env python3
"""
Test script for AddressBook, Record, Phone, and Name classes.
This script tests the functionality as described in the task requirements.
"""

from task import AddressBook, Record


def main():
    print("=" * 70)
    print("Testing AddressBook functionality")
    print("=" * 70)

    # Створення нової адресної книги
    book = AddressBook()

    # Створення запису для John
    john_record = Record("John")
    john_record.add_phone("1234567890")
    john_record.add_phone("5555555555")

    # Додавання запису John до адресної книги
    book.add_record(john_record)

    # Створення та додавання нового запису для Jane
    jane_record = Record("Jane")
    jane_record.add_phone("9876543210")
    book.add_record(jane_record)

    # Виведення всіх записів у книзі
    print("\n1. All contacts in book:")
    for name, record in book.data.items():
        print(record)

    # Знаходження та редагування телефону для John
    print("\n2. Editing John's phone:")
    john = book.find("John")
    john.edit_phone("1234567890", "1112223333")

    print(john)  # Виведення: Contact name: John, phones: 1112223333; 5555555555

    # Пошук конкретного телефону у записі John
    print("\n3. Finding specific phone for John:")
    found_phone = john.find_phone("5555555555")
    print(f"{john.name}: {found_phone}")  # Виведення: 5555555555

    # Видалення запису Jane
    print("\n4. Deleting Jane from the book:")
    book.delete("Jane")

    print("\n5. Remaining contacts after deletion:")
    for name, record in book.data.items():
        print(record)

    print("\n" + "=" * 70)
    print("Testing validation:")
    print("=" * 70)

    # Test phone validation
    print("\n6. Testing invalid phone number (9 digits):")
    try:
        invalid_phone = Record("Test")
        invalid_phone.add_phone("123456789")  # Should raise ValueError
    except ValueError as e:
        print(f"✅ Correctly caught error: {e}")

    print("\n7. Testing invalid phone number (letters):")
    try:
        invalid_phone = Record("Test2")
        invalid_phone.add_phone("abc123")  # Should raise ValueError
    except ValueError as e:
        print(f"✅ Correctly caught error: {e}")

    print("\n8. Testing valid phone number (10 digits):")
    try:
        valid_phone = Record("Test3")
        valid_phone.add_phone("1234567890")  # Should work
        print(f"✅ Valid phone added: {valid_phone}")
    except ValueError as e:
        print(f"❌ Unexpected error: {e}")

    print("\n" + "=" * 70)
    print("All tests completed!")
    print("=" * 70)


if __name__ == "__main__":
    main()
