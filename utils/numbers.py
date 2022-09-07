from typing import Union


def sanitize_price(price: str) -> Union[float, str]:
    """
    > The function takes in a price string and returns the digits in the price.

    :param price: The price string
    :return: The digits in the price.
    """
    # Strip the price string.
    stripped_price = price.strip()
    # Remove the dollar sign from the price.
    dollar_removed_price = stripped_price.replace('$', '')
    # Remove the rupee sign from the price.
    rupee_removed_price = dollar_removed_price.replace('रू', '')
    # Remove the comma from the price.
    comma_removed_price = rupee_removed_price.replace(',', '')
    try:
        return float(comma_removed_price)
    except ValueError:
        return comma_removed_price


def get_digits(string):
    _str = ''.join([i for i in string if i.isdigit()])
    try:
        return int(_str)
    except ValueError:
        return 0
