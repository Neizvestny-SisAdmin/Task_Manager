import subprocess
import psutil
import time
import logging
import sys

# Настройка логирования
logging.basicConfig(filename='process_monitor.log', level=logging.INFO,
                    format='%(asctime)s - %(pid)s - %(cpu)s - %(mem)s - %(command)s')

def get_processes():
    """Получает список процессов, запущенных на устройстве, фильтруя системные."""
    try:
        result = subprocess.check_output(['adb', 'shell', 'ps -A'], stderr=subprocess.STDOUT)
        output = result.decode('utf-8')
        processes = []
        for line in output.splitlines():
            if line.strip():
                parts = line.split()
                if len(parts) > 1:
                    pid = parts[0]
                    cpu = parts[1]
                    mem = parts[2]
                    command = ' '.join(parts[3:])
                    # Фильтрация системных процессов (пример) - может потребоваться адаптация
                    if not command.startswith("system") and not command.startswith("init"):
                        processes.append({'pid': pid, 'cpu': cpu, 'mem': mem, 'command': command})
        return processes
    except subprocess.CalledProcessError as e:
        logging.error(f"Ошибка при выполнении команды ADB: {e}")
        return []

def print_processes_table(processes):
    """Выводит список процессов в виде таблицы с указанием используемой памяти."""
    print("PID | CPU | MEM | COMMAND")
    print("----|-----|-----|--------")
    for process in processes:
        print(f"{process['pid']} | {process['cpu']} | {process['mem']} | {process['command']}")


def sort_processes_by_memory(processes):
    """Сортирует процессы по количеству использованной памяти (от большего к меньшему)."""
    return sorted(processes, key=lambda x: int(x['mem']), reverse=True)

def sort_processes_by_cpu(processes):
    """Сортирует процессы по количеству нагрузки на процессор (от большего к меньшему)."""
    return sorted(processes, key=lambda x: float(x['cpu']), reverse=True)

def kill_process(pid):
    """Убивает процесс по PID."""
    try:
        subprocess.check_output(['adb', 'shell', f'kill {pid}'], stderr=subprocess.STDOUT)
        logging.info(f"Процесс {pid} завершен.")
    except subprocess.CalledProcessError as e:
        logging.error(f"Ошибка при завершении процесса {pid}: {e}")

def filter_processes_by_name(processes, name):
    """Фильтрует процессы по имени."""
    filtered_processes = []
    for process in processes:
        if name.lower() in process['command'].lower():
            filtered_processes.append(process)
    return filtered_processes

def sort_processes_by_name(processes):
    """Сортирует процессы по имени."""
    return sorted(processes, key=lambda x: x['command'].lower())

def clear_list():
    """Очищает консоль и возвращает нас к выбору функций."""
    print("\n" * 50)  # Очищает консоль, выведя 50 пустых строк
    print("\nСписок процессов очищен.")
    time.sleep(2)


def stop_process():
    """Останавливает процесс после запроса PID."""
    while True:
        try:
            pid = input("Введите PID процесса, который нужно остановить: ")
            if not pid.isdigit():
                print("Неверный ввод. Пожалуйста, введите числовой PID.")
                continue
            pid = int(pid)
            kill_process(pid)
            break  # Выходим из цикла после успешного завершения процесса
        except ValueError:
            print("Неверный ввод. Пожалуйста, введите числовой PID.")
        except Exception as e:
            logging.error(f"Произошла ошибка при остановке процесса: {e}")
            print("Произошла ошибка при остановке процесса. Попробуйте еще раз.")

def search_process():
    """Осуществляет поиск по введенным символам."""
    search_term = input("Введите часть имени процесса для поиска: ")
    processes = get_processes()
    filtered_processes = filter_processes_by_name(processes, search_term)
    if filtered_processes:
        print("\nНайденные процессы:")
        print_processes_table(filtered_processes)
    else:
        print(f"Процессы, содержащие '{search_term}' не найдены.")


def main():
    """Основная функция для мониторинга процессов с интерактивным управлением."""
    while True:
        print("\nВыберите режим мониторинга:")
        print("1) Начать мониторинг всех процессов")
        print("2) Начать мониторинг только процессов приложения (исключая системные)")
        print("3) Очистить список")
        print("4) Поиск процесса")
        
        time.sleep(1)  # Небольшая задержка для лучшей читаемости меню

        choice = input("Введите номер варианта: ")

        if choice == '1':
            processes = get_processes()
            print_processes_table(processes)
        elif choice == '2':
            processes = get_processes()
            print_processes_table(processes)
        elif choice == '3':
            clear_list()
        elif choice == '4':
            search_process()
        else:
            print("Неверный выбор. Пожалуйста, выберите один из предложенных вариантов.")

        time.sleep(3)

if __name__ == "__main__":
    main()
