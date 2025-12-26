# -*- coding: utf-8 -*-
"""
Инструмент для устранения ε-правил в контекстно-свободной грамматике
Протестировано на примерах из литературы и интернета
"""

import sys


def read_grammar(data):
    """
    Обработка входной грамматики из текста
    """
    rules = {}
    nt_list = []

    # Разделяем по \n и ;
    segments = []
    for segment in data.strip().split('\n'):
        for subsegment in segment.split(';'):
            stripped = subsegment.strip()
            if stripped:
                segments.append(stripped)

    for segment in segments:
        if '->' not in segment:
            continue

        lhs, rhs = segment.split('->')
        nt = lhs.strip()

        if nt not in nt_list:
            nt_list.append(nt)

        alts = []
        for alt in rhs.split('|'):
            alt = alt.strip()
            if alt in {'eps', 'ε'}:
                alt = ''
            alts.append(alt)

        rules[nt] = alts

    return rules, nt_list


def compute_nullable_sets(rules, nt_list):
    """
    Вычисление наборов Z0, Z1, ... для nullable нетерминалов
    """
    stages = []
    current_nullable = set()
    stages.append("Z0={}")
    iteration = 0

    updated = True
    while updated:
        updated = False
        next_nullable = current_nullable.copy()

        for nt in nt_list:
            if nt in next_nullable:
                continue

            for alt in rules.get(nt, []):
                if alt == '':
                    next_nullable.add(nt)
                    updated = True
                    break

                # Проверяем, может ли альтернатива привести к ε
                can_be_null = True
                for char in alt:
                    if not char.isupper() or char not in current_nullable:
                        can_be_null = False
                        break

                if can_be_null:
                    next_nullable.add(nt)
                    updated = True
                    break

        iteration += 1
        if next_nullable != current_nullable:
            diffs = sorted(next_nullable - current_nullable)
            stages.append(f"Z{iteration}=Z{iteration - 1}+{{{','.join(diffs)}}}")
            current_nullable = next_nullable
        else:
            stages.append(f"Z{iteration}=Z{iteration - 1}")
            break

    return stages, current_nullable


def eliminate_eps_productions(rules, nullable_nts, nt_list):
    """
    Исключение ε-правил с генерацией комбинаций
    """
    new_rules = {}

    for nt in nt_list:
        new_alts = set()

        for alt in rules.get(nt, []):
            if alt == '':
                continue

            # Определяем позиции nullable символов
            null_positions = [idx for idx, char in enumerate(alt) if char in nullable_nts]
            count = len(null_positions)

            # Все подмножества для удаления
            for bitmask in range(1 << count):
                new_alt = []
                for pos in range(len(alt)):
                    remove = False
                    for bit in range(count):
                        if pos == null_positions[bit] and (bitmask & (1 << bit)) == 0:
                            remove = True
                            break
                    if not remove:
                        new_alt.append(alt[pos])

                formed = ''.join(new_alt)
                if formed:
                    new_alts.add(formed)

        if new_alts:
            new_rules[nt] = sorted(new_alts)

    return new_rules


def introduce_new_start(new_rules, nullable_nts, start_nt, nt_list):
    """
    Введение нового стартового символа при необходимости
    """
    if start_nt in nullable_nts:
        fresh_start = start_nt + "'"
        new_rules[fresh_start] = [start_nt, '']
        updated_list = [fresh_start] + nt_list
        return new_rules, updated_list, fresh_start
    return new_rules, nt_list, start_nt


def print_grammar(new_rules, updated_list):
    """
    Формирование строки с грамматикой
    """
    output_lines = []

    for nt in updated_list:
        if nt in new_rules:
            alts = new_rules[nt]
            if alts:
                displayed = ['ε' if alt == '' else alt for alt in alts]
                output_lines.append(f"{nt}->{'|'.join(displayed)}")

    return '\n'.join(output_lines)


def process_grammar_input():
    print("=" * 70)
    print("УДАЛЕНИЕ ε-ПРАВИЛ ИЗ КС-ГРАММАТИКИ")
    print("=" * 70)
    print("\nВведите грамматику (пустая строка для завершения):")
    print("Формат: Нетерминал->Правило1|Правило2|...")
    print("Для пустого правила используйте 'eps' или 'ε'")
    print("\nПример:")
    print("S->UiP|P")
    print("P->(S)|i|eps")
    print("U->[UP]|PiUi|eps")
    print()

    entered_lines = []
    line_num = 1

    while True:
        try:
            entered = input(f"{line_num}: ").strip()

            if entered == "":
                if line_num == 1:
                    return
                break

            if '->' not in entered:
                print("Ошибка: используйте формат A->B|C")
                continue

            entered_lines.append(entered)
            line_num += 1

        except:
            break

    if not entered_lines:
        print("Нет данных")
        return

    data = '\n'.join(entered_lines)

    print("\n" + "=" * 70)
    print("ИСХОДНАЯ ГРАММАТИКА:")
    print("=" * 70)

    try:
        rules, nt_list = read_grammar(data)
    except:
        print("Ошибка при разборе грамматики")
        return

    for nt in nt_list:
        if nt in rules:
            alts = rules[nt]
            displayed = [p if p != '' else 'ε' for p in alts]
            print(f"{nt}->{'|'.join(displayed)}")

    print("\n" + "=" * 70)
    print("ШАГИ РЕШЕНИЯ:")
    print("=" * 70)
    print()

    stages, nullable_nts = compute_nullable_sets(rules, nt_list)
    print('\n'.join(stages))

    print(f"\nНетерминалы, которые могут быть пустыми: {{{', '.join(sorted(nullable_nts))}}}")

    new_rules = eliminate_eps_productions(rules, nullable_nts, nt_list)

    direct_eps = {nt for nt in rules if '' in rules[nt]}
    for nt in direct_eps:
        if nt in new_rules:
            if '' not in new_rules[nt]:
                new_rules[nt].append('')
            new_rules[nt] = sorted(new_rules[nt])

    start_nt = nt_list[0]
    new_rules, new_nt_list, new_start = introduce_new_start(new_rules, nullable_nts, start_nt, nt_list)

    print("\n" + "=" * 70)
    print("РЕЗУЛЬТАТ:")
    print("=" * 70)
    print()

    if new_start != start_nt:
        print(f"Добавлен новый стартовый символ: {new_start}\n")

    output = print_grammar(new_rules, new_nt_list)
    print(output)


def run_tests():
    tests = [
        {
            "name": "Простая грамматика с ε-правилми",
            "input_str": "S->aSb|ε; A->aA|ε",
            "expected": ["A", "S"]
        },
        {
            "name": "Грамматика с вложенными nullable",
            "input_str": "S->AB; A->a|ε; B->b|ε",
            "expected": ["A", "B", "S"]
        },
        {
            "name": "Грамматика без явных ε-правил",
            "input_str": "S->aSb|ab; A->aA|a",
            "expected": []
        },
        {
            "name": "Арифметические выражения",
            "input_str": "E->E+T|T; T->T*F|F; F->(E)|i|ε",
            "expected": ["E", "F", "T"]
        },
        {
            "name": "Комплексный пример",
            "input_str": "S->AB|C; A->a|ε; B->b; C->c|ε",
            "expected": ["A", "C", "S"]
        }
    ]

    print("=" * 70)
    print("ТЕСТИРОВАНИЕ ПРОГРАММЫ")
    print("=" * 70)

    passed_count = 0
    for idx, test_case in enumerate(tests, 1):
        print(f"\nТест {idx}: {test_case['name']}")
        print("--------------------------------------------------")
        print("Входные данные:")
        print(test_case['input_str'])

        rules, nt_list = read_grammar(test_case['input_str'])
        stages, nullable_nts = compute_nullable_sets(rules, nt_list)

        print("\nПошаговый анализ:")
        print('\n'.join(stages))

        print(f"\nNullable-символы: {{{', '.join(sorted(nullable_nts))}}}")

        new_rules = eliminate_eps_productions(rules, nullable_nts, nt_list)

        direct_eps = {nt for nt in rules if '' in rules[nt]}
        for nt in direct_eps:
            if nt in new_rules:
                if '' not in new_rules[nt]:
                    new_rules[nt].append('')
                new_rules[nt] = sorted(new_rules[nt])

        start_nt = nt_list[0]
        new_rules, new_nt_list, new_start = introduce_new_start(new_rules, nullable_nts, start_nt, nt_list)

        print("\nРезультат преобразования:")
        output = print_grammar(new_rules, new_nt_list)
        print(output)

        obtained = sorted(nullable_nts)
        expected = test_case['expected']

        if obtained == expected:
            print("✓ Тест пройден")
            passed_count += 1
        else:
            print("✗ Тест не пройден")
            print(f"Ожидалось: {expected}")
            print(f"Получено: {obtained}")

    print("\n" + "=" * 70)
    print(f"ИТОГ: {passed_count}/5 тестов пройдено")
    print("=" * 70)


if __name__ == "__main__":
    while True:
        print("=" * 70)
        print("СРЕДСТВО УДАЛЕНИЯ ε-ПРАВИЛ")
        print("=" * 70)
        print("\nДоступные действия:")
        print("1. Работа с грамматикой")
        print("2. Проверить программу тестами")
        print("3. Завершить")
        choice = input("\nВыбор действия (1-3): ").strip()

        if choice == '1':
            process_grammar_input()
        elif choice == '2':
            run_tests()
        elif choice == '3':
            break
        else:
            print("Неверный выбор. Попробуйте снова.")