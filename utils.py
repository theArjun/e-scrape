def get_digits(price: str) -> int:
    """
    > The function takes in a price string and returns the digits in the price.

    :param price: The price string
    :return: The digits in the price.
    """
    # Remove the dollar sign from the price.
    price = price.replace('$', '')
    # Remove the comma from the price.
    price = price.replace(',', '')
    # Convert the price to float.
    price = float(price)
    # Convert the price to an integer.
    price = int(price)
    return price
