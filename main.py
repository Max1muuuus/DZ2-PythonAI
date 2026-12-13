import pandas as pd
from pathlib import Path


DATA_FILE = Path(__file__).parent / "data" / "students.csv"
COLUMNS = ["name", "grade"]
HIGH_GRADE_THRESHOLD = 90


def ensure_data_file() -> None:
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    if not DATA_FILE.exists():
        pd.DataFrame(columns=COLUMNS).to_csv(
            DATA_FILE, index=False, sep=";", encoding="utf-8-sig"
        )


def read_students() -> pd.DataFrame:
    ensure_data_file()
    try:
        students = pd.read_csv(
            DATA_FILE, delimiter=";", encoding="utf-8-sig"
        )
    except pd.errors.EmptyDataError:
        return pd.DataFrame(columns=COLUMNS)
    except pd.errors.ParserError as error:
        raise ValueError("Файл students.csv має неправильний формат CSV.") from error

    missing_columns = set(COLUMNS) - set(students.columns)
    if missing_columns:
        missing = ", ".join(sorted(missing_columns))
        raise ValueError(f"У файлі відсутні колонки: {missing}.")

    return students[COLUMNS]


def save_students(students: pd.DataFrame) -> None:
    ensure_data_file()
    students[COLUMNS].to_csv(
        DATA_FILE, index=False, sep=";", encoding="utf-8-sig"
    )


def add_student() -> None:
    name = input("Введіть ім'я студента: ").strip()
    if not name:
        print("Ім'я не може бути порожнім.")
        return

    try:
        grade = float(input("Введіть оцінку (0-100): ").strip())
    except ValueError:
        print("Оцінка має бути числом.")
        return

    if not 0 <= grade <= 100:
        print("Оцінка має бути в діапазоні від 0 до 100.")
        return

    students = read_students()
    new_student = pd.DataFrame([{"name": name, "grade": grade}])
    save_students(pd.concat([students, new_student], ignore_index=True))
    print(f"Студента {name} додано.")


def show_students() -> None:
    students = read_students()
    if students.empty:
        print("Список студентів порожній.")
        return

    print(students.to_string(index=False))


def search_by_name() -> None:
    query = input("Введіть ім'я для пошуку: ").strip().casefold()
    if not query:
        print("Пошуковий запит не може бути порожнім.")
        return

    students = read_students()
    matches = students[
        students["name"].astype(str).str.casefold().str.contains(query, regex=False)
    ]
    if matches.empty:
        print("Студентів за таким ім'ям не знайдено.")
        return

    print(matches.to_string(index=False))


def show_high_grades() -> None:
    students = read_students()
    high_grades = students[pd.to_numeric(students["grade"], errors="coerce") >= HIGH_GRADE_THRESHOLD]
    if high_grades.empty:
        print(f"Студентів з оцінкою {HIGH_GRADE_THRESHOLD} або вище немає.")
        return

    print(high_grades.to_string(index=False))


def calculate_average() -> None:
    students = read_students()
    if students.empty:
        print("Список студентів порожній.")
        return

    grades = pd.to_numeric(students["grade"], errors="coerce")
    if grades.notna().sum() == 0:
        print("У списку немає коректних оцінок.")
        return

    print(f"Середня оцінка: {grades.mean():.2f}")


def delete_student() -> None:
    name = input("Введіть ім'я студента для видалення: ").strip().casefold()
    if not name:
        print("Ім'я не може бути порожнім.")
        return

    students = read_students()
    names = students["name"].astype(str).str.casefold()
    matches = names == name
    if not matches.any():
        print("Студента з таким ім'ям не знайдено.")
        return

    save_students(students.loc[~matches])
    print(f"Студента {name} видалено.")


def print_menu() -> None:
    print(
        "\n1. Додати студента"
        "\n2. Переглянути всіх студентів"
        "\n3. Пошук за ім'ям"
        "\n4. Студенти з високими оцінками"
        "\n5. Обчислити середню оцінку"
        "\n6. Видалити студента"
        "\n0. Вийти"
    )


def main() -> None:
    actions = {
        "1": add_student,
        "2": show_students,
        "3": search_by_name,
        "4": show_high_grades,
        "5": calculate_average,
        "6": delete_student,
    }

    while True:
        print_menu()
        choice = input("Оберіть дію: ").strip()
        if choice == "0":
            print("До побачення!")
            break
        action = actions.get(choice)
        if action is None:
            print("Невірний вибір. Спробуйте ще раз.")
            continue

        try:
            action()
        except (OSError, ValueError) as error:
            print(f"Помилка: {error}")


if __name__ == "__main__":
    main()
