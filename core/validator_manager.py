import re
from consts import DEFAULT_UNIVERSAL_SET, SET_POSSIBLE_NAMES, SYSTEM_NAMES

PREFIX_OPS = "12"
POSTFIX_OPS = "'~"
BINARY_OPS = "+-/%#0"


def validate_set(set_: tuple) -> tuple:
    result = []
    for element in set_:
        if element not in result and element in DEFAULT_UNIVERSAL_SET:
            result.append(element)
    return result


def validate_brackets(operations_str: str) -> bool:
    stack = []
    for token in operations_str:
        if token == '(':
            stack.append('(')
        elif token == ')':
            if len(stack) == 0:
                return False
            del stack[-1]
    return stack == []


def is_valid_element(e: str) -> bool:
    if e == "":
        return False
    if len(e) == 1 and (e in SYSTEM_NAMES or e in SET_POSSIBLE_NAMES):
        return True
    return all(ch in "0123456789" for ch in e)


def validate_unordered_set_input(name: str, elements: str) -> tuple[bool, str, list]:
    if name not in SET_POSSIBLE_NAMES:
        return (False, 'As name you can use only A-Z letters.', ())
    result = []
    for raw in elements.split(","):
        element = raw.strip()
        if element == "":
            return (False, 'Empty element - check for double commas or trailing comma.', ())
        if not is_valid_element(element):
            return (False, 'As elements you can use only A-Z, a-z or numbers.', ())
        if element not in result:
            result.append(element)
    return (True, "", result)


def validate_operators(operations_str: str) -> bool:
    letters = SET_POSSIBLE_NAMES + SYSTEM_NAMES
    for i in range(len(operations_str)):
        token = operations_str[i]
        if token in PREFIX_OPS:
            if i == len(operations_str) - 1:
                return False
            if i != 0 and operations_str[i - 1] not in BINARY_OPS + PREFIX_OPS + "(":
                return False
            if operations_str[i + 1] not in letters + PREFIX_OPS + "(":
                return False
        elif token in POSTFIX_OPS:
            if i == 0 or operations_str[i - 1] not in letters + ")" + POSTFIX_OPS:
                return False
            if i != len(operations_str) - 1:
                next_tok = operations_str[i + 1]
                if next_tok not in BINARY_OPS + POSTFIX_OPS + ")":
                    if not (token == '~' and next_tok == '('):
                        return False
        elif token in BINARY_OPS:
            if (
                i == 0
                or i == len(operations_str) - 1
                or operations_str[i - 1] not in letters + ")" + POSTFIX_OPS
                or operations_str[i + 1] not in letters + PREFIX_OPS + "("
            ):
                return False
    return True


def validate_letters(operations_str: str) -> bool:
    letters = SET_POSSIBLE_NAMES + SYSTEM_NAMES
    for i in range(len(operations_str)):
        token = operations_str[i]
        if token not in letters:
            continue
        if i != 0 and operations_str[i - 1] in letters + ")" + POSTFIX_OPS:
            return False
        if i != len(operations_str) - 1 and operations_str[i + 1] in letters + PREFIX_OPS:
            return False
    return True


def has_important_symbols(operations_str: str) -> bool:
    was_letter = False
    allowed = SYSTEM_NAMES + SET_POSSIBLE_NAMES + "()" + PREFIX_OPS + POSTFIX_OPS + BINARY_OPS
    for token in operations_str:
        if token not in allowed:
            return False
        elif token in SYSTEM_NAMES or token in SET_POSSIBLE_NAMES:
            was_letter = True
    return was_letter


def operations_is_valid(operation_str: str) -> bool:
    return (
        has_important_symbols(operation_str)
        and validate_brackets(operation_str)
        and validate_operators(operation_str)
        and validate_letters(operation_str)
    )


def validate_expression_output(expression: str = '', to_latex: bool = False, to_system_format: bool = False) -> str:
    expression = expression.replace(" ", '')
    if to_latex:
        expression = expression.replace('+', r" \cup ")
        expression = expression.replace('-', r" \cap ")
        expression = expression.replace("/", r" \setminus ")
        expression = expression.replace("%", r" \triangle ")
        expression = expression.replace("'", r' ^c ')
        expression = expression.replace("#", "×")
        expression = expression.replace("1", "pr₁")
        expression = expression.replace("2", "pr₂")
        expression = expression.replace("0", "∘")
        expression = expression.replace("~", "⁻¹")
    elif to_system_format:
        expression = expression.replace(r"\cup", '+')
        expression = expression.replace(r"\cap", '-')
        expression = expression.replace(r"\setminus", '/')
        expression = expression.replace(r"\triangle", '%')
        expression = expression.replace(r'^c', "'")
        expression = expression.replace("×", "#")
        expression = expression.replace("pr₁", "1")
        expression = expression.replace("pr₂", "2")
        expression = expression.replace("∘", "0")
        expression = expression.replace("⁻¹", "~")
    return expression
