import re
import core.set_calculation_manager as scm
from consts import DEFAULT_UNIVERSAL_SET, SYSTEM_NAMES


def save_set(set_: tuple, set_map: dict) -> str:
    for letter in SYSTEM_NAMES:
        if letter not in set_map:
            set_map[letter] = set_
            return letter
    return ''


def erase_system_set(set_names: list[str], set_map: dict) -> None:
    for set_name in set_names:
        if len(set_name) == 1 and set_name in SYSTEM_NAMES:
            set_map.pop(set_name, None)


def create_operation(sets: list[str], set_map: dict, operand: str = None) -> str:
    status, result = False, ()
    if operand in ("'", "~", "1", "2"):
        if operand == "'":
            U = set_map[sets[1]] if len(sets) > 1 and sets[1] is not None else None
            status, result = scm.get_complement(A=set_map[sets[0]], U=U)
        elif operand == "~":
            status, result = scm.get_inversion(set_map[sets[0]])
        elif operand == "1":
            status, result = scm.get_projection(set_map[sets[0]], mode=1)
        elif operand == "2":
            status, result = scm.get_projection(set_map[sets[0]], mode=2)

        if not status:
            return ''
        new_name = save_set(result, set_map)
        if new_name == '':
            return ''
        erase_system_set([sets[0]], set_map)
        return new_name

    if len(sets) != 2:
        return ''
    if operand == '+':
        status, result = scm.get_union(set_map[sets[0]], set_map[sets[1]])
    elif operand == '-':
        status, result = scm.get_intersection(set_map[sets[0]], set_map[sets[1]])
    elif operand == '/':
        status, result = scm.get_difference(set_map[sets[0]], set_map[sets[1]])
    elif operand == '%':
        status, result = scm.get_symmetric_difference(set_map[sets[0]], set_map[sets[1]])
    elif operand == '#':
        status, result = scm.get_decartic_multiple(set_map[sets[0]], set_map[sets[1]])
    elif operand == '0':
        status, result = scm.get_composition(set_map[sets[0]], set_map[sets[1]])

    if not status:
        return ''
    new_name = save_set(result, set_map)
    if new_name == '':
        return ''
    erase_system_set(sets, set_map)
    return new_name


def count_prefix_projections(operation_str: str, set_map: dict) -> str:
    s = operation_str
    i = len(s) - 1
    while i >= 0:
        if s[i] in ("1", "2") and i + 1 < len(s) and s[i + 1] != '(':
            letter = s[i + 1]
            operation_result = create_operation([letter], set_map, s[i])
            if operation_result == '':
                return ''
            s = s[:i] + operation_result + s[i + 2:]
        i -= 1
    return s


def count_postfix_unary(operation_str: str, U: str, set_map: dict) -> str:
    s = operation_str
    i = 0
    while i < len(s):
        if s[i] in ("'", "~") and i > 0 and s[i - 1] != ')':
            letter = s[i - 1]
            args = [letter, U] if s[i] == "'" else [letter]
            operation_result = create_operation(args, set_map, s[i])
            if operation_result == '':
                return ''
            s = s[:i - 1] + operation_result + s[i + 1:]
        else:
            i += 1
    return s


def count_all_brackets(operation_str: str, U: str, set_map: dict) -> str:
    s = operation_str
    while '(' in s:
        j = s.rfind('(')
        k = s.find(')', j)
        inside = s[j + 1 : k]
        res = get_operation(inside, set_map)
        if res == '':
            return ''
        s = s[:j] + res + s[k + 1:]
    return s


def count_binary_operations(operation_str: str, set_map: dict, operators: str) -> str:
    s = operation_str
    i = 0
    while i < len(s):
        if s[i] in operators:
            left_set, right_set = s[i - 1], s[i + 1]
            operation_result = create_operation([left_set, right_set], set_map, s[i])
            if operation_result == '':
                return ''
            s = s[:i - 1] + operation_result + s[i + 2:]
        else:
            i += 1
    return s


def processing_images_and_preimages(operation_str: str, set_map: dict) -> tuple[bool, str]:
    pattern = r"(\([A-Za-z0-9\+\-\%\/\#~']+\)|[A-Za-z])(~?)(\([A-Za-z0-9\+\-\%\/\#~']+\))"
    while True:
        match = re.search(pattern, operation_str)
        if not match:
            break
        left_raw, is_preimage, right_raw = match.groups()
        left_expr = left_raw[1:-1] if left_raw.startswith('(') else left_raw
        right_expr = right_raw[1:-1]

        comp1 = get_operation(left_expr, set_map)
        comp2 = get_operation(right_expr, set_map)
        if not comp1 or not comp2:
            return False, operation_str

        func = scm.get_preimage if is_preimage == '~' else scm.get_image
        status, operation_result = func(set_map[comp1], set_map[comp2])
        if not status:
            return False, operation_str

        new_name = save_set(operation_result, set_map)
        if new_name == '':
            return False, operation_str
        erase_system_set([comp1, comp2], set_map)
        operation_str = operation_str[:match.start()] + new_name + operation_str[match.end():]

    return True, operation_str


def get_operation(operation_str: str, set_map: dict) -> str:
    U = 'U'
    if U not in set_map:
        set_map[U] = DEFAULT_UNIVERSAL_SET

    ok, operation_str = processing_images_and_preimages(operation_str, set_map)
    if not ok:
        return ''

    if '1' in operation_str or '2' in operation_str:
        operation_str = count_prefix_projections(operation_str, set_map)
    if "'" in operation_str or '~' in operation_str:
        operation_str = count_postfix_unary(operation_str, U, set_map)

    if '(' in operation_str or ')' in operation_str:
        operation_str = count_all_brackets(operation_str, U, set_map)

    if '1' in operation_str or '2' in operation_str:
        operation_str = count_prefix_projections(operation_str, set_map)
    if "'" in operation_str or '~' in operation_str:
        operation_str = count_postfix_unary(operation_str, U, set_map)

    if '#' in operation_str or '0' in operation_str:
        operation_str = count_binary_operations(operation_str, set_map, '#0')
    if '-' in operation_str:
        operation_str = count_binary_operations(operation_str, set_map, '-')
    if '+' in operation_str or '/' in operation_str or '%' in operation_str:
        operation_str = count_binary_operations(operation_str, set_map, '+/%')

    return operation_str
