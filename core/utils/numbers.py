from typing import Union

from icecream import ic


def sanitize_price(price: str) -> Union[float, str]:
    """
    > The function takes in a price string and returns the digits in the price.

    :param price: The price string
    :return: The digits in the price.
    """
    prefixes = [
        'Rs.',
        'रु',
    ]
    for prefix in prefixes:
        if prefix in price:
            price = price.replace(prefix, '').strip()
    if '.' in price:
        rupee, paisa = price.split('.')
        paisa = get_digits(paisa)
    else:
        rupee, paisa = price, '00'
    rupee = get_digits(rupee)
    return float(f'{rupee}.{paisa}')


def get_digits(string: str) -> int:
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


def replace_code_text(string: str) -> str:
    return string.replace('CODE: ', '')
