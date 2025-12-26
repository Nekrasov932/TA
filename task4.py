# -*- coding: utf-8 -*-
"""
Программный модуль для устранения цепных правил в формальных грамматиках
"""

import sys
from typing import Dict, List, Set


class ChainRuleEliminator:
    """Процессор для удаления цепных правил из грамматик"""

    def __init__(self):
        self.ordered_nonterminals = []
        self.original_productions = {}

    def parse_grammar_input(self, grammar_input: str) -> None:
        """Разбор входной грамматики"""
        grammar_lines = [line.strip() for line in grammar_input.strip().split('\n')
                         if line.strip()]

        for line_num, line in enumerate(grammar_lines):
            if '->' not in line:
                continue

            left_part, right_part = line.split('->')
            left_symbol = left_part.strip()

            if left_symbol not in self.ordered_nonterminals:
                self.ordered_nonterminals.append(left_symbol)

            production_list = []
            for prod in right_part.split('|'):
                prod = prod.strip()
                if prod == 'eps':
                    prod = 'ε'
                production_list.append(prod)

            self.original_productions[left_symbol] = production_list

    def _identify_all_nonterminals(self) -> Set[str]:
        """Определяет все нетерминалы грамматики"""
        all_nonterminals = set(self.original_productions.keys())

        # Ищем нетерминалы в правых частях правил
        for prods in self.original_productions.values():
            for prod in prods:
                # Если продукция - одиночный символ и начинается с заглавной буквы
                if len(prod) == 1 and prod.isupper():
                    all_nonterminals.add(prod)

        return all_nonterminals

    def _is_single_nonterminal(self, production: str) -> bool:
        """Проверяет, является ли продукция одиночным нетерминалом"""
        if production == 'ε':
            return False

        # Простое правило: если строка состоит из одного символа и это заглавная буква
        if len(production) == 1 and production.isupper():
            return True

        return False

    def _find_transitive_closure(self) -> Dict[str, Set[str]]:
        """Находит транзитивное замыкание для цепных правил"""
        all_nonterminals = self._identify_all_nonterminals()
        closure_dict = {nt: {nt} for nt in all_nonterminals}

        changed = True
        while changed:
            changed = False

            for current_nt in list(closure_dict.keys()):
                if current_nt not in self.original_productions:
                    continue

                old_set = closure_dict[current_nt].copy()

                for reachable_nt in list(closure_dict[current_nt]):
                    if reachable_nt in self.original_productions:
                        for prod in self.original_productions[reachable_nt]:
                            if self._is_single_nonterminal(prod):
                                closure_dict[current_nt].add(prod)
                                if prod in closure_dict:
                                    closure_dict[current_nt].update(closure_dict[prod])

                if closure_dict[current_nt] != old_set:
                    changed = True

        return closure_dict

    def _generate_step_by_step_solution(self, closure: Dict[str, Set[str]]) -> str:
        """Создает пошаговое решение"""
        step_sections = []

        for nt in self.ordered_nonterminals:
            if nt not in self.original_productions:
                continue

            steps = [f"{nt}) Z0 = {{{nt}}}"]
            current_set = {nt}
            iteration = 1

            while True:
                new_set = current_set.copy()

                for chain_nt in list(current_set):
                    if chain_nt in self.original_productions:
                        for prod in self.original_productions[chain_nt]:
                            if self._is_single_nonterminal(prod):
                                new_set.add(prod)

                if iteration == 1:
                    steps.append(f"Z{iteration} = {{{','.join(sorted(new_set))}}}")
                else:
                    if current_set != new_set:
                        steps.append(f"Z{iteration} = {{{','.join(sorted(new_set))}}}")
                    else:
                        steps.append(f"Z{iteration} = Z{iteration - 1}")
                        break

                if current_set == new_set:
                    steps.append(f"Z{iteration + 1} = Z{iteration}")
                    break

                current_set = new_set
                iteration += 1

            step_sections.append('\n'.join(steps))

        return '\n\n'.join(step_sections)

    def eliminate_chain_rules(self) -> Dict[str, List[str]]:
        """Удаляет цепные правила из грамматики"""
        closure = self._find_transitive_closure()
        new_grammar = {}

        for nt in self.ordered_nonterminals:
            if nt not in self.original_productions:
                continue

            unique_productions = set()

            # Для каждого достижимого нетерминала добавляем его нецепные продукции
            sorted_chain = sorted(
                closure.get(nt, {nt}),
                key=lambda x: (self.ordered_nonterminals.index(x)
                               if x in self.ordered_nonterminals
                               else len(self.ordered_nonterminals))
            )

            for chain_nt in sorted_chain:
                if chain_nt in self.original_productions:
                    for prod in self.original_productions[chain_nt]:
                        if not self._is_single_nonterminal(prod):
                            prod_key = prod.replace('ε', 'eps')
                            unique_productions.add(prod_key)

            # Преобразуем обратно в список и сортируем
            sorted_prods = sorted(unique_productions)

            # Заменяем 'eps' обратно на 'ε'
            final_prods = [p if p != 'eps' else 'ε' for p in sorted_prods]

            new_grammar[nt] = final_prods

        return new_grammar

    def format_output(self, grammar: Dict[str, List[str]]) -> str:
        """Форматирует грамматику для вывода"""
        output_lines = []

        for nt in self.ordered_nonterminals:
            if nt in grammar and grammar[nt]:
                prods = [p.replace('ε', 'eps') for p in grammar[nt]]
                output_lines.append(f"{nt}->{'|'.join(prods)}")

        return '\n'.join(output_lines)


def interactive_workflow():
    """Интерактивный режим работы"""
    print("=" * 70)
    print("УДАЛЕНИЕ ЦЕПНЫХ ПРАВИЛ ИЗ ГРАММАТИК")
    print("=" * 70)
    print("\nВвод грамматики:")
    print("- Каждое правило на новой строке")
    print("- Формат: Нетерминал -> Продукция1 | Продукция2 | ...")
    print("- Для пустой строки используйте 'eps'")
    print("- Пустая строка завершает ввод")

    processor = ChainRuleEliminator()
    input_lines = []
    line_counter = 1

    print("\nВводите правила:")
    while True:
        try:
            user_line = input(f"{line_counter}: ").strip()

            if user_line == "":
                if line_counter == 1:
                    print("Программа завершена.")
                    return
                break

            if '->' not in user_line:
                print("  Используйте '->' для разделения")
                continue

            input_lines.append(user_line)
            line_counter += 1

        except KeyboardInterrupt:
            print("\nРабота прервана.")
            return

    if not input_lines:
        return

    grammar_text = '\n'.join(input_lines)
    processor.parse_grammar_input(grammar_text)

    print("\n" + "=" * 70)
    print("РЕЗУЛЬТАТ АНАЛИЗА")
    print("=" * 70)

    print("\nИсходная грамматика:")
    for nt in processor.ordered_nonterminals:
        if nt in processor.original_productions:
            prods = [p.replace('ε', 'eps') for p in processor.original_productions[nt]]
            print(f"{nt}->{'|'.join(prods)}")

    closure = processor._find_transitive_closure()

    print("\nПоиск цепных правил:")
    print(processor._generate_step_by_step_solution(closure))

    new_grammar = processor.eliminate_chain_rules()

    print("\nГрамматика без цепных правил:")
    print(processor.format_output(new_grammar))

    print("\nТранзитивное замыкание:")
    for nt in processor.ordered_nonterminals:
        if nt in closure:
            print(f"Из {nt} достижимы: {{{', '.join(sorted(closure[nt]))}}}")


def execute_tests():
    """Выполнение тестов"""
    test_scenarios = [
        {
            "description": "Тест 1: С ε-правилами",
            "input": "S->A|a\nA->B|eps\nB->b",
            "expected_output": "S->a|b|eps\nA->b|eps\nB->b"
        },
        {
            "description": "Тест 2: Разветвленная структура",
            "input": "S->A|B|a\nA->C|b\nB->D|c\nC->d\nD->e",
            "expected_output": "S->a|b|c|d|e\nA->b|d\nB->c|e\nC->d\nD->e"
        },
        {
            "description": "Тест 3: Цикл",
            "input": "S->A|a\nA->S|b",
            "expected_output": "S->a|b\nA->a|b"
        },
        {
            "description": "Тест 4: Комбинированный случай",
            "input": "S->AB|A|B\nA->a|C\nB->b\nC->c",
            "expected_output": "S->AB|a|b|c\nA->a|c\nB->b\nC->c"
        },
        {
            "description": "Тест 5: Длинная цепочка",
            "input": "S->A\nA->B\nB->C\nC->c",
            "expected_output": "S->c\nA->c\nB->c\nC->c"
        }
    ]

    print("=" * 70)
    print("ПРОВЕРКА РАБОТОСПОСОБНОСТИ")
    print("=" * 70)

    successful_tests = 0

    for idx, test in enumerate(test_scenarios, 1):
        print(f"\n{test['description']}")
        print("-" * 50)

        eliminator = ChainRuleEliminator()
        eliminator.parse_grammar_input(test['input'])

        print("Входные данные:")
        print(test['input'].replace('\n', '; '))

        result = eliminator.eliminate_chain_rules()
        actual_output = eliminator.format_output(result)

        print("\nПолученный результат:")
        print(actual_output)

        # Сравнение результатов
        actual_lines = sorted([line.strip() for line in actual_output.split('\n') if line.strip()])
        expected_lines = sorted([line.strip() for line in test['expected_output'].split('\n') if line.strip()])

        # Сравнение как множеств продукций
        actual_dict = {}
        for line in actual_lines:
            nt, prods = line.split('->')
            actual_dict[nt.strip()] = set([p.strip() for p in prods.split('|')])

        expected_dict = {}
        for line in expected_lines:
            nt, prods = line.split('->')
            expected_dict[nt.strip()] = set([p.strip() for p in prods.split('|')])

        if actual_dict == expected_dict:
            print("✓ Успешно")
            successful_tests += 1
        else:
            print("✗ Не совпадает")
            print(f"Ожидалось: {test['expected_output']}")

    print("\n" + "=" * 70)
    print(f"ИТОГ: {successful_tests}/{len(test_scenarios)} тестов пройдено")
    print("=" * 70)


def program_entry_point():
    """Точка входа в программу"""
    print("=" * 70)
    print("СРЕДСТВО УДАЛЕНИЯ ЦЕПНЫХ ПРАВИЛ")
    print("=" * 70)
    print("\nДоступные действия:")
    print("1. Работа с грамматикой")
    print("2. Проверить программу тестами")
    print("3. Завершить")

    while True:
        try:
            selection = input("\nВыбор действия (1-3): ").strip()

            if selection == '1':
                interactive_workflow()
                break
            elif selection == '2':
                execute_tests()
                break
            elif selection == '3':
                print("Работа завершена.")
                sys.exit(0)
            else:
                print("Введите 1, 2 или 3.")
        except KeyboardInterrupt:
            print("\nЗавершение.")
            sys.exit(0)


if __name__ == "__main__":
    program_entry_point()