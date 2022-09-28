from typing import Union


def sanitize_price(price: str) -> Union[float, str]:
    """
    > The function takes in a price string and returns the digits in the price.

    :param price: The price string
    :return: The digits in the price.
    """
    sanitized_price = ''.join(
        char for char in price if char.isdigit() or char == '.')
    try:
        return float(sanitized_price)
    except ValueError:
        return sanitized_price


def get_digits(string):
    """
    It takes a string, removes all non-digit characters, and returns the resulting integer

    :param string: The string to search for digits
    :return: the integer value of the string.
    """
    _str = ''.join([i for i in string if i.isdigit()])
    try:
        return int(_str)
    except ValueError:
        return 0


def replace_code_text(str):
    return str.replace('CODE: ', '')
