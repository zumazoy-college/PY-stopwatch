import time
import threading
import os
from datetime import datetime

running = False
start_time = 0
elapsed_time = 0
history = []
current_user = None
current_time = "Текущее время: 00:00:00"
was_stopped = False

def register():
    global current_user
    username = input("Введите имя пользователя: ")
    password = input("Введите пароль: ")

    if os.path.exists("users.txt"):
        with open("users.txt", "r", encoding="utf-8") as file:
            users = file.readlines()
            for user in users:
                if username == user.split(":")[0]:
                    print("Пользователь с таким именем уже существует.")
                    return

    with open("users.txt", "a", encoding="utf-8") as file:
        file.write(f"{username}:{password}\n")
    print("Регистрация прошла успешно.")
    current_user = username
    log_action("Пользователь зарегистрировался и авторизовался")

def login():
    global current_user, history
    username = input("Введите имя пользователя: ")
    password = input("Введите пароль: ")

    if os.path.exists("users.txt"):
        with open("users.txt", "r", encoding="utf-8") as file:
            users = file.readlines()
            for user in users:
                if username == user.split(":")[0] and password == user.split(":")[1].strip():
                    print("Авторизация прошла успешно.")
                    current_user = username
                    log_action("Пользователь авторизовался")
                    history = import_user_history(username)
                    return
    print("Неверное имя пользователя или пароль.")

def log_action(action, error=False):
    def write_log():
        timestamp = datetime.now().strftime("%d.%m.%Y %H:%M:%S")
        log_entry = f"[{'ERROR' if error else 'INFO'}] [{timestamp}] [{current_user}] – {action}\n"
        with open("actions.log", "a", encoding="utf-8") as log_file:
            log_file.write(log_entry)

    log_thread = threading.Thread(target=write_log, daemon=True)
    log_thread.start()

def update_time():
    global running, start_time, elapsed_time, current_time
    while True:
        if running:
            current_time = time.time() - start_time + elapsed_time
            hours = int(current_time // 3600)
            minutes = int((current_time % 3600) // 60)
            seconds = int(current_time % 60)
            current_time = f"Текущее время: {hours:02}:{minutes:02}:{seconds:02}"
        time.sleep(1)

def start_stopwatch():
    global running, start_time, history, was_stopped
    if not running:
        running = True
        start_time = time.time()
        was_stopped = False
        history.append({
            "start_time": datetime.now().strftime("%d.%m.%Y %H:%M:%S"),
            "reset_time": None,
            "total_time": 0
        })
        log_action("Секундомер запущен")
    else:
        print("Секундомер уже запущен.")

def stop_stopwatch():
    global running, elapsed_time, start_time, history, was_stopped
    if running:
        running = False
        elapsed_time += time.time() - start_time
        history[-1]["total_time"] = elapsed_time
        was_stopped = True
        log_action("Секундомер остановлен")
    else:
        print("Сначала запустите секундомер.")

def resume_stopwatch():
    global running, start_time, was_stopped
    if not running and was_stopped:
        running = True
        start_time = time.time()
        log_action("Секундомер продолжен")
    elif not was_stopped:
        print("Сначала остановите секундомер.")
    else:
        print("Секундомер уже запущен.")

def reset_stopwatch():
    global running, elapsed_time, start_time, history, current_time, was_stopped
    if running:
        print("Сначала остановите секундомер.")
    elif elapsed_time == 0:
        print("Секундомер не был запущен.")
    else:
        running = False
        elapsed_time = 0
        start_time = 0
        current_time = "Текущее время: 00:00:00"
        history[-1]["reset_time"] = datetime.now().strftime("%d.%m.%Y %H:%M:%S")
        was_stopped = False
        log_action("Секундомер сброшен")
        export_user_history(current_user, history)

def import_user_history(username):
    def load_history():
        _history = []
        if os.path.exists(f"{username}_history.txt"):
            with open(f"{username}_history.txt", "r", encoding="utf-8") as file:
                for line in file:
                    parts = line.strip().split(" | ")
                    _history.append({
                        "start_time": parts[0],
                        "reset_time": parts[1],
                        "total_time": float(parts[2])
                    })
        return _history

    history_thread = threading.Thread(target=load_history, daemon=True)
    history_thread.start()
    history_thread.join() # Ожидание завершения потока, чтобы вернуть результат
    return load_history()

def export_user_history(username, _history):
    def save_history():
        with open(f"{username}_history.txt", "w", encoding="utf-8") as file:
            for entry in _history:
                file.write(f"{entry['start_time']} | {entry['reset_time']} | {entry['total_time']}\n")

    save_thread = threading.Thread(target=save_history, daemon=True)
    save_thread.start()

def view_history():
    if history:
        print("\nИстория работы с секундомером:")
        for i, entry in enumerate(history, 1):
            print(f"Запуск {i}.")
            print(f"    Время секундомера - {entry['total_time']:.2f} секунд")
            print(f"    Запущен в {entry['start_time']}")
            if entry['reset_time']:
                print(f"    Сброшен в {entry['reset_time']}")
            print()
        log_action("Пользователь просмотрел историю")
    else:
        print("\nИстория пуста.")

def logout():
    global running, start_time, elapsed_time, history, current_user, current_time, was_stopped
    log_action("Пользователь вышел из аккаунта")
    running = False
    start_time = 0
    elapsed_time = 0
    current_time = "Текущее время: 00:00:00"
    was_stopped = False
    history = []
    current_user = None
    print("Вы вышли из аккаунта.")


def main():
    global current_user, current_time

    time_thread = threading.Thread(target=update_time, daemon=True)
    time_thread.start()

    while True:
        if not current_user:
            print("\n1. Регистрация")
            print("2. Авторизация")
            print("3. Выход")
            choice = input("Выберите действие: ")
            try:
                if choice == "1":
                    register()
                elif choice == "2":
                    login()
                elif choice == "3":
                    break
                else:
                    print("Неверный выбор.")
            except Exception as e:
                log_action(f"Ошибка при выборе действия: {str(e)}", error=True)
        else:
            print(f"\nМеню секундомера [{current_user}]:")
            print(current_time)
            print("1. Запустить")
            print("2. Остановить")
            print("3. Продолжить")
            print("4. Сбросить")
            print("5. Посмотреть историю")
            print("6. Выйти из аккаунта")
            print("7. Выйти из программы")
            choice = input("Выберите действие: ")
            try:
                if choice == "1":
                    start_stopwatch()
                elif choice == "2":
                    stop_stopwatch()
                elif choice == "3":
                    resume_stopwatch()
                elif choice == "4":
                    reset_stopwatch()
                elif choice == "5":
                    view_history()
                elif choice == "6":
                    logout()
                elif choice == "7":
                    break
                else:
                    print("Неверный выбор.")
            except Exception as e:
                log_action(f"Ошибка при выборе действия: {str(e)}", error=True)

if __name__ == "__main__":
    main()