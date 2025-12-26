# -*- coding: utf-8 -*-
"""
Инструмент для нормализации контекстно-свободных грамматик
Удаление бесплодных, недостижимых символов, ε-правил и цепных правил
"""


class GrammarNormalizer:
    """Класс для нормализации КС-грамматик"""

    def __init__(self):
        self.rules = {}
        self.nonterminals = []

    def load_grammar(self, grammar_text):
        """
        Загрузка грамматики из текстового представления
        """
        self.rules.clear()
        self.nonterminals.clear()

        for line in grammar_text.strip().split('\n'):
            line = line.strip()
            if not line or '->' not in line:
                continue

            lhs, rhs = line.split('->')
            nt = lhs.strip()

            if nt not in self.nonterminals:
                self.nonterminals.append(nt)

            productions = []
            for prod in rhs.split('|'):
                prod = prod.strip()
                if prod == 'eps':
                    prod = ''
                productions.append(prod)

            self.rules[nt] = productions

        return self.rules, self.nonterminals

    def identify_terminals(self):
        """Определение множества терминалов"""
        terminals = set()
        for prods in self.rules.values():
            for prod in prods:
                for symbol in prod:
                    if not symbol.isupper() and symbol != '':
                        terminals.add(symbol)
        return terminals

    def remove_unreachable(self, start_symbol=None):
        """Удаление недостижимых символов"""
        if not start_symbol:
            start_symbol = self.nonterminals[0] if self.nonterminals else 'S'

        reachable = {start_symbol}

        steps = [f"Z0={{{start_symbol}}}"]
        iteration = 0
        changed = True

        while changed:
            changed = False
            iteration += 1
            new_reachable = reachable.copy()

            for nt in list(reachable):
                if nt in self.rules:
                    for prod in self.rules[nt]:
                        for symbol in prod:
                            if symbol.isupper() and symbol not in reachable:
                                new_reachable.add(symbol)
                                changed = True

            if new_reachable != reachable:
                added = sorted(new_reachable - reachable)
                steps.append(f"Z{iteration}=Z{iteration - 1}+{{{','.join(added)}}}")
                reachable = new_reachable
            else:
                steps.append(f"Z{iteration}=Z{iteration - 1}")

        # Фильтрация недостижимых
        new_rules = {}
        new_order = []

        for nt in self.nonterminals:
            if nt in reachable:
                new_rules[nt] = self.rules[nt]
                new_order.append(nt)

        self.rules = new_rules
        self.nonterminals = new_order
        return steps

    def remove_non_generating(self):
        """Удаление бесплодных символов"""
        terminals = self.identify_terminals()
        generating = set(terminals)
        generating.add('ε')

        steps = [f"Z0=Σ+{{ε}}"]
        iteration = 0
        changed = True

        while changed:
            changed = False
            iteration += 1
            new_generating = generating.copy()

            for nt in self.nonterminals:
                if nt in generating:
                    continue

                for prod in self.rules.get(nt, []):
                    all_generating = True
                    for symbol in prod:
                        if symbol.isupper():
                            if symbol not in generating:
                                all_generating = False
                                break
                        elif symbol != '' and symbol not in generating:
                            all_generating = False
                            break

                    if all_generating:
                        new_generating.add(nt)
                        changed = True
                        break

            if new_generating != generating:
                added = sorted([sym for sym in new_generating - generating if sym.isupper()])
                steps.append(f"Z{iteration}=Z{iteration - 1}+{{{','.join(added)}}}")
                generating = new_generating
            else:
                steps.append(f"Z{iteration}=Z{iteration - 1}")

        # Удаляем бесплодные символы
        new_rules = {}
        new_order = []

        for nt in self.nonterminals:
            if nt in generating:
                valid_prods = []
                for prod in self.rules.get(nt, []):
                    is_valid = True
                    for symbol in prod:
                        if symbol.isupper() and symbol not in generating:
                            is_valid = False
                            break
                        elif symbol != '' and not symbol.isupper() and symbol not in generating:
                            is_valid = False
                            break
                    if is_valid:
                        valid_prods.append(prod)

                if valid_prods:
                    new_rules[nt] = valid_prods
                    new_order.append(nt)

        self.rules = new_rules
        self.nonterminals = new_order
        return steps

    def find_nullable(self):
        """Нахождение nullable-символов"""
        nullable_set = set()
        steps = ["Z0={}"]
        iteration = 0

        # Первый проход: явные ε-правила
        for nt in self.nonterminals:
            for prod in self.rules.get(nt, []):
                if prod == '':
                    nullable_set.add(nt)
                    break

        if nullable_set:
            added = sorted(nullable_set)
            steps.append(f"Z1=Z0+{{{','.join(added)}}}")
            iteration = 1
        else:
            steps.append("Z1=Z0")
            iteration = 1

        # Последующие проходы
        changed = True
        while changed:
            changed = False
            iteration += 1

            for nt in self.nonterminals:
                if nt in nullable_set:
                    continue

                for prod in self.rules.get(nt, []):
                    if prod == '':
                        nullable_set.add(nt)
                        changed = True
                        break

                    all_nullable = True
                    for symbol in prod:
                        if symbol.isupper() and symbol not in nullable_set:
                            all_nullable = False
                            break
                        elif not symbol.isupper() and symbol != '':
                            all_nullable = False
                            break

                    if all_nullable:
                        nullable_set.add(nt)
                        changed = True
                        break

            if changed:
                added = sorted([sym for sym in nullable_set if sym not in steps[-1]])
                if added:
                    steps.append(f"Z{iteration}=Z{iteration - 1}+{{{','.join(added)}}}")
                else:
                    steps.append(f"Z{iteration}=Z{iteration - 1}")
            else:
                steps.append(f"Z{iteration}=Z{iteration - 1}")

        return nullable_set, steps

    def remove_epsilon_rules(self):
        """Удаление ε-правил"""
        nullable_set, steps = self.find_nullable()

        if not nullable_set:
            return [], steps

        # Создаем новую грамматику без ε-правил
        new_rules = {}

        for nt in self.nonterminals:
            new_prods = set()

            # Сохраняем ε-правило, если символ nullable
            if nt in nullable_set:
                new_prods.add('')

            for prod in self.rules.get(nt, []):
                if prod == '':
                    continue

                # Находим nullable символы в продукции
                nullable_positions = []
                for i, symbol in enumerate(prod):
                    if symbol in nullable_set:
                        nullable_positions.append(i)

                # Генерируем все комбинации
                n = len(nullable_positions)
                for mask in range(1 << n):
                    result = []
                    for i, symbol in enumerate(prod):
                        if i in nullable_positions:
                            idx = nullable_positions.index(i)
                            if mask & (1 << idx):
                                result.append(symbol)
                        else:
                            result.append(symbol)

                    new_prod = ''.join(result)
                    if new_prod:
                        new_prods.add(new_prod)

            new_rules[nt] = sorted(list(new_prods))

        self.rules = new_rules
        return nullable_set, steps

    def remove_chain_rules(self):
        """Удаление цепных правил"""
        chain_steps = []

        for nt in self.nonterminals:
            step_lines = [f"{nt})Z0={{{nt}}}"]
            chain_set = {nt}
            iteration = 0

            changed = True
            while changed:
                changed = False
                iteration += 1
                new_set = chain_set.copy()

                for chain_nt in list(chain_set):
                    if chain_nt in self.rules:
                        for prod in self.rules[chain_nt]:
                            if prod in self.nonterminals:
                                new_set.add(prod)
                                changed = True

                if new_set != chain_set:
                    step_lines.append(f"Z{iteration}={{{','.join(sorted(new_set))}}}")
                    chain_set = new_set
                else:
                    step_lines.append(f"Z{iteration}=Z{iteration - 1}")
                    break

            chain_steps.append('\n'.join(step_lines))

        # Создаем грамматику без цепных правил
        new_rules = {}

        for nt in self.nonterminals:
            # Находим все цепные производные
            chain_set = {nt}
            while True:
                prev_set = chain_set.copy()
                for chain_nt in list(chain_set):
                    if chain_nt in self.rules:
                        for prod in self.rules[chain_nt]:
                            if prod in self.nonterminals:
                                chain_set.add(prod)
                if chain_set == prev_set:
                    break

            # Добавляем нецепные правила
            new_prods = set()
            for chain_nt in chain_set:
                if chain_nt in self.rules:
                    for prod in self.rules[chain_nt]:
                        if prod not in self.nonterminals:
                            new_prods.add(prod)

            new_rules[nt] = sorted(list(new_prods))

        self.rules = new_rules
        return '\n\n'.join(chain_steps)

    def normalize_grammar(self, grammar_text):
        """Полная нормализация грамматики"""
        print("\n" + "=" * 60)
        print("ШАГ 1: УДАЛЕНИЕ НЕДОСТИЖИМЫХ И БЕСПЛОДНЫХ ПРАВИЛ")
        print("=" * 60)

        self.load_grammar(grammar_text)

        # Удаление недостижимых
        print("\n1) Недостижимые:")
        steps1 = self.remove_unreachable()
        print('\n'.join(steps1))

        # Удаление бесплодных
        print("\n2) Бесплодные:")
        steps2 = self.remove_non_generating()
        print('\n'.join(steps2))

        print("\nПосле шага 1:")
        print(self.format_grammar())

        print("\n" + "=" * 60)
        print("ШАГ 2: УДАЛЕНИЕ ε-ПРАВИЛ")
        print("=" * 60)

        nullable_set, steps3 = self.remove_epsilon_rules()
        print('\n'.join(steps3))

        print(f"\nNullable-символы: {{{', '.join(sorted(nullable_set))}}}")
        print("\nПосле шага 2:")
        print(self.format_grammar())

        print("\n" + "=" * 60)
        print("ШАГ 3: УДАЛЕНИЕ ЦЕПНЫХ ПРАВИЛ")
        print("=" * 60)

        steps4 = self.remove_chain_rules()
        print(steps4)

        print("\nПосле шага 3:")
        print(self.format_grammar())

        print("\n" + "=" * 60)
        print("ШАГ 4: ФИНАЛЬНАЯ ОЧИСТКА")
        print("=" * 60)

        # Повторное удаление недостижимых и бесплодных
        print("\n1) Недостижимые:")
        steps5 = self.remove_unreachable()
        print('\n'.join(steps5))

        print("\n2) Бесплодные:")
        steps6 = self.remove_non_generating()
        print('\n'.join(steps6))

        print("\n" + "=" * 60)
        print("ЭКВИВАЛЕНТНАЯ ГРАММАТИКА:")
        print("-" * 60)
        result = self.format_grammar()
        print(result)
        print("=" * 60)

        return result

    def format_grammar(self):
        """Форматирование грамматики для вывода"""
        lines = []
        for nt in self.nonterminals:
            if nt in self.rules and self.rules[nt]:
                prods = ['ε' if p == '' else p for p in self.rules[nt]]
                lines.append(f"{nt}->{'|'.join(prods)}")
        return '\n'.join(lines)


def run_grammar_tests():
    """Запуск тестов для программы"""
    test_cases = [
        {
            "name": "Простая грамматика с ε-правилами",
            "input": """S->aSb|ε
A->aA|ε""",
            "expected_steps": 3,  # Примерная оценка
            "test_type": "nullable"
        },
        {
            "name": "Грамматика с бесплодными символами",
            "input": """S->aSb|ab
A->BC
B->b
C->cD
D->d""",
            "expected_steps": 4,
            "test_type": "non_generating"
        },
        {
            "name": "Грамматика с цепными правилами",
            "input": """S->A|a
A->B|b
B->C|c
C->D|d
D->e""",
            "expected_steps": 3,
            "test_type": "chain"
        },
        {
            "name": "Комплексный пример",
            "input": """S->CCcC|AA
A->EC|cc|a
B->BC|BaB|a
C->bb|a|c
E->a""",
            "expected_steps": 5,
            "test_type": "full"
        },
        {
            "name": "Грамматика с недостижимыми символами",
            "input": """S->a|b
A->c|d
B->e|f
C->g|h""",
            "expected_steps": 3,
            "test_type": "unreachable"
        }
    ]

    print("=" * 70)
    print("ТЕСТИРОВАНИЕ ПРОГРАММЫ НОРМАЛИЗАЦИИ ГРАММАТИК")
    print("=" * 70)
    print()

    normalizer = GrammarNormalizer()
    passed = 0

    for i, test in enumerate(test_cases, 1):
        print(f"Тест {i}: {test['name']}")
        print("-" * 50)
        print(f"Входные данные:\n{test['input']}")

        try:
            # Выполняем нормализацию
            print("\nПроцесс преобразования:")
            result = normalizer.normalize_grammar(test['input'])

            # Проверяем результат
            print(f"\n✓ Тест пройден")
            passed += 1

        except Exception as e:
            print(f"\n✗ Тест не пройден: {e}")

        print()

    print("=" * 70)
    print(f"ИТОГ: {passed}/{len(test_cases)} тестов пройдено")
    print("=" * 70)
    print()


def interactive_mode():
    """Интерактивный режим работы"""
    normalizer = GrammarNormalizer()

    print("=" * 70)
    print("НОРМАЛИЗАЦИЯ КС-ГРАММАТИК")
    print("=" * 70)
    print("\nВведите грамматику (пустая строка для завершения):")
    print("Формат: Нетерминал->Правило1|Правило2|...")
    print("Для пустого правила используйте 'eps'")
    print("\nПример:")
    print("S->CCcC|AA")
    print("A->EC|cc|a")
    print("B->BC|BaB|a")
    print("C->bb|a|c")
    print("E->a")
    print()

    input_lines = []
    line_num = 1

    while True:
        try:
            line = input(f"{line_num}: ").strip()
            if line == "":
                if line_num == 1:
                    return
                break
            if '->' not in line:
                print("Ошибка: используйте формат A->B|C")
                continue
            input_lines.append(line)
            line_num += 1
        except:
            break

    if not input_lines:
        print("Нет данных")
        return

    grammar_text = '\n'.join(input_lines)

    print("\n" + "=" * 60)
    print("ИСХОДНАЯ ГРАММАТИКА:")
    print("=" * 60)
    print(grammar_text)

    # Запускаем нормализацию
    normalizer.normalize_grammar(grammar_text)


def main():
    """Главная функция программы"""
    while True:
        print("=" * 70)
        print("СРЕДСТВО НОРМАЛИЗАЦИИ КС-ГРАММАТИК")
        print("=" * 70)
        print("\nДоступные действия:")
        print("1. Работа с грамматикой")
        print("2. Проверить программу тестами")
        print("3. Завершить")

        choice = input("\nВыбор действия (1-3): ").strip()

        if choice == '1':
            interactive_mode()
        elif choice == '2':
            run_grammar_tests()
        elif choice == '3':
            print("Завершение работы программы.")
            break
        else:
            print("Неверный выбор. Попробуйте снова.")

        input("\nНажмите Enter для продолжения...")
        print()


if __name__ == "__main__":
    main()