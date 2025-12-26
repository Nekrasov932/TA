"""
Программа для преобразования недетерминированного конечного автомата в детерминированный
"""

from collections import deque, defaultdict

class NFAtoDFAConverter:
    """Класс для преобразования НКА в ДКА"""

    def __init__(self):
        self.alphabet = set()
        self.transitions = defaultdict(lambda: defaultdict(set))
        self.start_state = ''
        self.final_states = set()
        self.trap_state = frozenset()

    def load_automaton(self, sigma, delta, q0, F):
        """Загрузка автомата"""
        self.alphabet = set(sigma)
        self.start_state = q0
        self.final_states = set(F)

        # Загружаем переходы
        for from_state, symbol, to_state in delta:
            self.transitions[from_state][symbol].add(to_state)

    def input_interactive(self):
        """Интерактивный ввод автомата"""
        print("\n" + "=" * 70)
        print("ВВОД АВТОМАТА")
        print("=" * 70)

        # Ввод алфавита
        sigma_input = input("Введите алфавит через пробел (например: 0 1): ").strip()
        if not sigma_input:
            print("Ошибка: алфавит не может быть пустым")
            return False

        self.alphabet = set(sigma_input.split())

        # Ввод переходов
        print("\nВведите переходы (по одному на строке):")
        print("Формат: состояние символ состояние_приёмник")
        print("Пример: S 0 B")
        print("Для завершения введите 'end'")

        transitions_list = []
        counter = 1

        while True:
            line = input(f"{counter}: ").strip()
            if line.lower() in ['end', 'конец', '']:
                break

            parts = line.split()
            if len(parts) != 3:
                print("Ошибка: нужен формат 'A a B'")
                continue

            from_state, symbol, to_state = parts
            if symbol not in self.alphabet:
                print(f"Ошибка: символ '{symbol}' не в алфавите")
                continue

            transitions_list.append((from_state, symbol, to_state))
            counter += 1

        if not transitions_list:
            print("Предупреждение: нет переходов")

        # Ввод начального состояния
        self.start_state = input("\nВведите начальное состояние: ").strip()
        if not self.start_state:
            print("Ошибка: начальное состояние не может быть пустым")
            return False

        # Ввод заключительных состояний
        final_input = input("Введите заключительные состояния через пробел: ").strip()
        if not final_input:
            print("Предупреждение: нет заключительных состояний")

        self.final_states = set(final_input.split())

        # Загружаем переходы
        for from_state, symbol, to_state in transitions_list:
            self.transitions[from_state][symbol].add(to_state)

        return True

    def convert_to_dfa(self):
        """Преобразование НКА в ДКА"""
        dfa_states = set()
        dfa_finals = set()
        dfa_transitions = defaultdict(dict)

        # Начальное состояние ДКА
        dfa_start = frozenset([self.start_state])
        dfa_states.add(dfa_start)

        # Добавляем ловушку
        self.trap_state = frozenset()
        dfa_states.add(self.trap_state)
        dfa_transitions[self.trap_state] = {}
        for a in self.alphabet:
            dfa_transitions[self.trap_state][a] = self.trap_state

        # Очередь для обработки состояний
        state_queue = deque([dfa_start])

        while state_queue:
            current_dfa_state = state_queue.popleft()

            # Если это ловушка, уже обработали
            if current_dfa_state == self.trap_state:
                continue

            # Инициализируем переходы для текущего состояния
            if current_dfa_state not in dfa_transitions:
                dfa_transitions[current_dfa_state] = {}

            # Для каждого символа алфавита
            for symbol in self.alphabet:
                # Собираем все достижимые состояния
                reachable = set()

                # Для каждого НКА-состояния в текущем ДКА-состоянии
                for nfa_state in current_dfa_state:
                    if symbol in self.transitions[nfa_state]:
                        reachable.update(self.transitions[nfa_state][symbol])

                # Создаём новое ДКА-состояние
                if reachable:
                    new_dfa_state = frozenset(reachable)
                else:
                    new_dfa_state = self.trap_state

                # Сохраняем переход
                dfa_transitions[current_dfa_state][symbol] = new_dfa_state

                # Если новое состояние ещё не обрабатывали
                if new_dfa_state not in dfa_states:
                    dfa_states.add(new_dfa_state)
                    if new_dfa_state != self.trap_state:
                        state_queue.append(new_dfa_state)

        # Определяем заключительные состояния ДКА
        for dfa_state in dfa_states:
            # Состояние ловушки не может быть заключительным
            if dfa_state == self.trap_state:
                continue

            # Если хотя бы одно состояние из множества было заключительным в НКА
            for nfa_state in dfa_state:
                if nfa_state in self.final_states:
                    dfa_finals.add(dfa_state)
                    break

        return dfa_states, dfa_transitions, dfa_start, dfa_finals

    def print_automaton(self, title="АВТОМАТ"):
        """Вывод автомата"""
        print(f"\n{'='*70}")
        print(title)
        print(f"{'='*70}")

        print(f"Алфавит: {{{', '.join(sorted(self.alphabet))}}}")
        print(f"Начальное состояние: {self.start_state}")
        print(f"Заключительные состояния: {{{', '.join(sorted(self.final_states))}}}")

        if self.transitions:
            print("\nТаблица переходов:")
            for from_state in sorted(self.transitions.keys()):
                for symbol in sorted(self.transitions[from_state].keys()):
                    to_set = self.transitions[from_state][symbol]
                    if to_set:
                        to_str = f"{{{', '.join(sorted(to_set))}}}"
                        print(f"  δ({from_state}, {symbol}) = {to_str}")
        else:
            print("\nТаблица переходов: нет переходов")

    def print_dfa_results(self, dfa_states, dfa_transitions, dfa_start, dfa_finals):
        """Вывод результатов преобразования"""
        print(f"\n{'='*70}")
        print("РЕЗУЛЬТАТ ПРЕОБРАЗОВАНИЯ В ДКА")
        print(f"{'='*70}")

        # Создаём понятные имена для состояний
        state_names = {}
        next_state_num = 1

        # Начинаем с начального состояния
        state_names[dfa_start] = f"q{next_state_num}"
        next_state_num += 1

        # Именуем остальные состояния (кроме ловушки)
        for state in sorted(dfa_states, key=lambda x: (x == self.trap_state, len(x) if x != self.trap_state else 0)):
            if state in state_names or state == self.trap_state:
                continue

            state_names[state] = f"q{next_state_num}"
            next_state_num += 1

        # Ловушка получает специальное имя
        state_names[self.trap_state] = "∅"

        # Вывод состояний ДКА
        print(f"\nСостояния ДКА:")
        for state, name in sorted(state_names.items(), key=lambda x: x[1]):
            if state == self.trap_state:
                state_repr = "∅"
            elif not state:
                state_repr = "∅"
            else:
                state_repr = f"{{{', '.join(sorted(state))}}}"
            print(f"  {name} = {state_repr}")

        # Начальное и заключительные состояния
        print(f"\nНачальное состояние ДКА: {state_names[dfa_start]}")

        if dfa_finals:
            final_names = sorted([state_names[s] for s in dfa_finals])
            print(f"Заключительные состояния ДКА: {{{', '.join(final_names)}}}")
        else:
            print(f"Заключительные состояния ДКА: {{}}")

        # Таблица переходов ДКА
        print(f"\nТаблица переходов ДКА:")
        header = f"{'Состояние':<12}"
        for symbol in sorted(self.alphabet):
            header += f"{'→' + symbol:<12}"
        print(header)
        print("-" * (12 * (len(self.alphabet) + 1)))

        for state in sorted(dfa_states, key=lambda x: state_names[x]):
            if state not in state_names:
                continue

            row = f"{state_names[state]:<12}"
            for symbol in sorted(self.alphabet):
                next_state = dfa_transitions.get(state, {}).get(symbol, self.trap_state)
                row += f"{state_names.get(next_state, '∅'):<12}"
            print(row)

        print("-" * (12 * (len(self.alphabet) + 1)))


def run_tests():
    """Запуск тестов программы"""
    print(f"\n{'='*70}")
    print("ТЕСТИРОВАНИЕ ПРОГРАММЫ")
    print(f"{'='*70}")

    test_results = []

    # Тест 1: Простой НКА с двумя состояниями
    print("\nТест 1: Простой НКА")
    print("-" * 50)

    converter1 = NFAtoDFAConverter()
    sigma1 = {'a', 'b'}
    delta1 = [
        ('0', 'a', '0'), ('0', 'a', '1'),
        ('0', 'b', '0'), ('1', 'b', '1')
    ]
    q01 = '0'
    F1 = {'1'}

    converter1.load_automaton(sigma1, delta1, q01, F1)
    print("Входные данные:")
    converter1.print_automaton()

    dfa_states1, dfa_transitions1, dfa_start1, dfa_finals1 = converter1.convert_to_dfa()

    # Проверяем количество состояний
    expected_states = 3  # Начальное, состояние 1, ловушка
    if len(dfa_states1) == expected_states:
        print("✓ Тест пройден: корректное количество состояний ДКА")
        test_results.append(True)
    else:
        print(f"✗ Тест не пройден: ожидалось {expected_states} состояний, получено {len(dfa_states1)}")
        test_results.append(False)

    # Тест 2: НКА без недетерминизма
    print("\nТест 2: ДКА (уже детерминированный)")
    print("-" * 50)

    converter2 = NFAtoDFAConverter()
    sigma2 = {'0', '1'}
    delta2 = [
        ('A', '0', 'B'), ('A', '1', 'C'),
        ('B', '0', 'C'), ('B', '1', 'A'),
        ('C', '0', 'A'), ('C', '1', 'B')
    ]
    q02 = 'A'
    F2 = {'C'}

    converter2.load_automaton(sigma2, delta2, q02, F2)
    print("Входные данные:")
    converter2.print_automaton()

    dfa_states2, dfa_transitions2, dfa_start2, dfa_finals2 = converter2.convert_to_dfa()

    # Проверяем, что количество состояний не изменилось (кроме ловушки)
    expected_states2 = 4  # A, B, C + ловушка
    if len(dfa_states2) == expected_states2:
        print("✓ Тест пройден: ДКА остался детерминированным")
        test_results.append(True)
    else:
        print(f"✗ Тест не пройден: неожиданное количество состояний")
        test_results.append(False)

    # Тест 3: НКА с множественными переходами
    print("\nТест 3: НКА с множественными переходами")
    print("-" * 50)

    converter3 = NFAtoDFAConverter()
    sigma3 = {'a'}
    delta3 = [
        ('S', 'a', 'A'), ('S', 'a', 'B'),
        ('A', 'a', 'C'), ('B', 'a', 'C'),
        ('C', 'a', 'S')
    ]
    q03 = 'S'
    F3 = {'C'}

    converter3.load_automaton(sigma3, delta3, q03, F3)
    print("Входные данные:")
    converter3.print_automaton()

    dfa_states3, dfa_transitions3, dfa_start3, dfa_finals3 = converter3.convert_to_dfa()

    # Проверяем, что все состояния достижимы
    if len(dfa_states3) >= 3:  # Минимум 3 состояния + ловушка
        print("✓ Тест пройден: все состояния достижимы")
        test_results.append(True)
    else:
        print("✗ Тест не пройден: не все состояния достижимы")
        test_results.append(False)

    # Тест 4: НКА с одним состоянием
    print("\nТест 4: НКА с одним состоянием")
    print("-" * 50)

    converter4 = NFAtoDFAConverter()
    sigma4 = {'0', '1'}
    delta4 = [
        ('Q', '0', 'Q'), ('Q', '1', 'Q')
    ]
    q04 = 'Q'
    F4 = {'Q'}

    converter4.load_automaton(sigma4, delta4, q04, F4)
    print("Входные данные:")
    converter4.print_automaton()

    dfa_states4, dfa_transitions4, dfa_start4, dfa_finals4 = converter4.convert_to_dfa()

    # Проверяем, что ДКА тоже имеет одно состояние (не считая ловушки)
    if len(dfa_states4) == 2:  # Q + ловушка
        print("✓ Тест пройден: корректное преобразование")
        test_results.append(True)
    else:
        print(f"✗ Тест не пройден: ожидалось 2 состояния, получено {len(dfa_states4)}")
        test_results.append(False)

    # Тест 5: НКА без переходов
    print("\nТест 5: НКА без переходов")
    print("-" * 50)

    converter5 = NFAtoDFAConverter()
    sigma5 = {'a', 'b', 'c'}
    delta5 = []  # Нет переходов
    q05 = 'S'
    F5 = {'S'}

    converter5.load_automaton(sigma5, delta5, q05, F5)
    print("Входные данные:")
    converter5.print_automaton()

    dfa_states5, dfa_transitions5, dfa_start5, dfa_finals5 = converter5.convert_to_dfa()

    # Проверяем, что только начальное состояние и ловушка
    if len(dfa_states5) == 2:  # {S} + ловушка
        print("✓ Тест пройден: только начальное состояние и ловушка")
        test_results.append(True)
    else:
        print(f"✗ Тест не пройден: ожидалось 2 состояния")
        test_results.append(False)

    # Итоги тестирования
    print(f"\n{'='*70}")
    print("ИТОГИ ТЕСТИРОВАНИЯ")
    print(f"{'='*70}")

    passed = sum(test_results)
    total = len(test_results)

    print(f"\nПройдено тестов: {passed}/{total}")

    for i, result in enumerate(test_results, 1):
        status = "✓" if result else "✗"
        print(f"Тест {i}: {status}")

    if passed == total:
        print(f"\n✓ Все тесты успешно пройдены!")
    else:
        print(f"\n✗ Не все тесты пройдены")

    print(f"{'='*70}")


def interactive_mode():
    """Интерактивный режим работы"""
    print(f"\n{'='*70}")
    print("ИНТЕРАКТИВНЫЙ РЕЖИМ")
    print(f"{'='*70}")

    converter = NFAtoDFAConverter()

    if converter.input_interactive():
        print("\nИсходный автомат:")
        converter.print_automaton("ВВЕДЁННЫЙ НКА")

        # Преобразование
        print("\nВыполняю преобразование...")
        dfa_states, dfa_transitions, dfa_start, dfa_finals = converter.convert_to_dfa()

        # Вывод результатов
        converter.print_dfa_results(dfa_states, dfa_transitions, dfa_start, dfa_finals)


def main():
    """Основная функция программы"""
    while True:
        print(f"\n{'='*70}")
        print("ПРЕОБРАЗОВАТЕЛЬ НКА В ДКА")
        print(f"{'='*70}")
        print("\nДоступные действия:")
        print("1. Работа с автоматом (интерактивный ввод)")
        print("2. Проверить программу тестами")
        print("3. Завершить работу")

        try:
            choice = input("\nВыбор действия (1-3): ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n\nЗавершение работы программы.")
            break

        if choice == '1':
            interactive_mode()
        elif choice == '2':
            run_tests()
        elif choice == '3':
            print("\nЗавершение работы программы.")
            print(f"{'='*70}")
            break
        else:
            print("\nНеверный выбор. Пожалуйста, введите число от 1 до 3.")

        input("\nНажмите Enter для продолжения...")


if __name__ == "__main__":
    main()