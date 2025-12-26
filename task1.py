# -*- coding: utf-8 -*-
"""
Инструмент для исключения бесполезных правил в контекстно-свободной грамматике
"""


def read_grammar(data):
    """
    Обработка грамматики из текстового ввода
    """
    rules = {}
    nt_sequence = []

    segments = []
    for part in data.strip().split('\n'):
        for subpart in part.split(';'):
            cleaned = subpart.strip()
            if cleaned:
                segments.append(cleaned)

    for segment in segments:
        if '->' not in segment:
            continue

        lhs, rhs = segment.split('->')
        nt = lhs.strip()

        if nt not in nt_sequence:
            nt_sequence.append(nt)

        options = []
        for option in rhs.split('|'):
            option = option.strip()
            if option == 'eps':
                option = ''
            options.append(option)

        rules[nt] = options

    return rules, nt_sequence


def identify_terminals(rules):
    """
    Определение всех терминалов в правилах
    """
    terms = set()
    for options in rules.values():
        for option in options:
            for char in option:
                if char.islower() or char.isdigit() or char in '()+*@[]':
                    terms.add(char)
    return terms


def eliminate_non_productive(rules, nt_sequence):
    """
    Исключение непроизводительных символов
    """
    terms = identify_terminals(rules)
    productive = set(terms)
    productive.add('ε')

    phases = []
    phase = 0
    phases.append(f"Z{phase}=Σ+{{ε}}")

    modified = True
    while modified:
        modified = False
        updated_productive = productive.copy()

        for nt in nt_sequence:
            if nt in updated_productive:
                continue

            for option in rules.get(nt, []):
                all_productive = True
                for char in option:
                    if char.isupper():
                        if char not in productive:
                            all_productive = False
                            break
                    else:
                        if char != '' and char not in productive:
                            all_productive = False
                            break

                if all_productive:
                    updated_productive.add(nt)
                    modified = True
                    break

        phase += 1
        if updated_productive != productive:
            new_adds = sorted([s for s in updated_productive - productive if s.isupper()])
            phases.append(f"Z{phase}=Z{phase - 1}+{{{','.join(new_adds)}}}")
            productive = updated_productive
        else:
            phases.append(f"Z{phase}=Z{phase - 1}")
            break

    updated_rules = {}
    updated_sequence = []

    for nt in nt_sequence:
        if nt in productive:
            valid_options = []
            for option in rules.get(nt, []):
                valid = True
                for char in option:
                    if char.isupper() and char not in productive:
                        valid = False
                        break
                    elif char != '' and not char.isupper() and char not in productive:
                        valid = False
                        break

                if valid:
                    valid_options.append(option)

            if valid_options:
                updated_rules[nt] = valid_options
                updated_sequence.append(nt)

    return updated_rules, updated_sequence, phases


def eliminate_inaccessible(rules, nt_sequence, initial_nt):
    """
    Исключение недоступных символов от стартового
    """
    accessible = {initial_nt}

    phases = []
    phase = 0
    phases.append(f"Z{phase}={{{initial_nt}}}")

    modified = True
    while modified:
        modified = False
        updated_accessible = accessible.copy()

        for nt in list(accessible):
            if nt in rules:
                for option in rules[nt]:
                    for char in option:
                        if char.isupper() and char not in accessible:
                            updated_accessible.add(char)
                            modified = True

        phase += 1
        if updated_accessible != accessible:
            new_adds = sorted(list(updated_accessible - accessible))
            phases.append(f"Z{phase}=Z{phase - 1}+{{{','.join(new_adds)}}}")
            accessible = updated_accessible
        else:
            phases.append(f"Z{phase}=Z{phase - 1}")
            break

    updated_rules = {}
    updated_sequence = []

    for nt in nt_sequence:
        if nt in accessible:
            updated_rules[nt] = rules[nt]
            updated_sequence.append(nt)

    return updated_rules, updated_sequence, phases


def generate_output(rules, nt_sequence):
    """
    Подготовка грамматики к выводу
    """
    output = []

    for nt in nt_sequence:
        if nt in rules:
            options = rules[nt]
            if options:
                shown = []
                for option in options:
                    if option == '':
                        shown.append('ε')
                    else:
                        shown.append(option)
                output.append(f"{nt}->{'|'.join(shown)}")

    return '\n'.join(output)


def process_grammar():
    print("=" * 70)
    print("УДАЛЕНИЕ БЕСПОЛЕЗНЫХ ПРАВИЛ ИЗ КС-ГРАММАТИКИ")
    print("=" * 70)
    print("\nВведите грамматику (пустая строка для завершения):")
    print("Формат: Нетерминал->Правило1|Правило2|...")
    print("Для пустого правила используйте 'eps'")
    print("\nПример:")
    print("S->Ab|Bb")
    print("A->ab|+B|@C")
    print("B->*C")
    print("C->BA|Cb")
    print()

    entered = []
    num = 1

    while True:
        try:
            entry = input(f"{num}: ").strip()

            if entry == "":
                if num == 1:
                    return
                break

            if '->' not in entry:
                print("Ошибка: используйте формат A->B|C")
                continue

            entered.append(entry)
            num += 1

        except:
            break

    if not entered:
        print("Нет данных")
        return

    data = '\n'.join(entered)

    print("\n" + "=" * 70)
    print("ИСХОДНАЯ ГРАММАТИКА:")
    print("=" * 70)

    try:
        rules, sequence = read_grammar(data)
    except:
        print("Ошибка при разборе грамматики")
        return

    terms = identify_terminals(rules)
    print(f"Терминалы в грамматике: {{{', '.join(sorted(terms))}}}")

    for nt in sequence:
        if nt in rules:
            options = rules[nt]
            shown = [p if p != '' else 'ε' for p in options]
            print(f"{nt}->{'|'.join(shown)}")

    print("\n" + "=" * 70)
    print("ШАГ 1: УДАЛЕНИЕ БЕСПЛОДНЫХ СИМВОЛОВ")
    print("=" * 70)
    print("\n(бесплодные)")

    rules1, sequence1, phases1 = eliminate_non_productive(rules, sequence)
    print('\n'.join(phases1))

    print("\nПосле удаления бесплодных символов:")
    out1 = generate_output(rules1, sequence1)
    print(out1)

    print("\n" + "=" * 70)
    print("ШАГ 2: УДАЛЕНИЕ НЕДОСТИЖИМЫХ СИМВОЛОВ")
    print("=" * 70)

    if rules1 and sequence1:
        initial = sequence1[0]
        print(f"\n(недостижимые, стартовый символ: {initial})")

        rules2, sequence2, phases2 = eliminate_inaccessible(rules1, sequence1, initial)
        print('\n'.join(phases2))

        print("\n" + "=" * 70)
        print("РЕЗУЛЬТАТ:")
        print("=" * 70)
        print()

        out2 = generate_output(rules2, sequence2)
        print(out2)

        orig_count = sum(len(options) for options in rules.values())
        fin_count = sum(len(options) for options in rules2.values())
        deleted = orig_count - fin_count

        print(f"\nУдалено бесполезных правил: {deleted}")
    else:
        print("\nПосле удаления бесплодных символов грамматика пуста!")
        print("Результат: пустая грамматика")


def run_tests():
    test_cases = [
        {
            "name": "Простая грамматика с бесплодными символами",
            "input": "S->Aa|B; A->a; B->C; C->C",
            "expected": ["A", "S"]
        },
        {
            "name": "Грамматика с недостижимыми символами",
            "input": "S->a; A->b",
            "expected": ["S"]
        },
        {
            "name": "Грамматика без бесполезных символов",
            "input": "S->Aa; A->a",
            "expected": ["A", "S"]
        },
        {
            "name": "Грамматика с ε-правилами и бесполезными",
            "input": "S->A|eps; A->B|eps; B->b|C; C->C",
            "expected": ["A", "B", "S"]
        },
        {
            "name": "Комплексный пример",
            "input": "S->Ab|Bb; A->ab|+B|@C; B->*C; C->BA|Cb",
            "expected": ["A", "S"]
        }
    ]

    print("=" * 70)
    print("ТЕСТИРОВАНИЕ ПРОГРАММЫ")
    print("=" * 70)

    success = 0
    for idx, case in enumerate(test_cases, 1):
        print(f"\nТест {idx}: {case['name']}")
        print("--------------------------------------------------")
        print("Входные данные:")
        print(case['input'])

        rules, sequence = read_grammar(case['input'])

        rules1, sequence1, phases1 = eliminate_non_productive(rules, sequence)

        if rules1 and sequence1:
            initial = sequence1[0]
            rules2, sequence2, phases2 = eliminate_inaccessible(rules1, sequence1, initial)
        else:
            rules2, sequence2, phases2 = {}, [], [f"Z0={{}}", f"Z1=Z0"]

        print("\nПошаговый анализ:")
        print("Шаг 1 (бесплодные):")
        print('\n'.join(phases1))
        print("Шаг 2 (недостижимые):")
        print('\n'.join(phases2))

        print(f"\nUseful-символы: {{{', '.join(sorted(sequence2))}}}")

        print("\nРезультат преобразования:")
        out = generate_output(rules2, sequence2)
        print(out)

        obtained = sorted(sequence2)
        expected = sorted(case['expected'])

        if obtained == expected:
            print("✓ Тест пройден")
            success += 1
        else:
            print("✗ Тест не пройден")
            print(f"Ожидалось: {expected}")
            print(f"Получено: {obtained}")

    print("\n" + "=" * 70)
    print(f"ИТОГ: {success}/5 тестов пройдено")
    print("=" * 70)


if __name__ == "__main__":
    while True:
        print("=" * 70)
        print("СРЕДСТВО УДАЛЕНИЯ БЕСПОЛЕЗНЫХ ПРАВИЛ")
        print("=" * 70)
        print("\nДоступные действия:")
        print("1. Работа с грамматикой")
        print("2. Проверить программу тестами")
        print("3. Завершить")
        selection = input("\nВыбор действия (1-3): ").strip()

        if selection == '1':
            process_grammar()
        elif selection == '2':
            run_tests()
        elif selection == '3':
            break
        else:
            print("Неверный выбор. Попробуйте снова.")