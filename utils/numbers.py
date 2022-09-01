def get_price(price: str) -> float:
    """
    > The function takes in a price string and returns the digits in the price.

    :param price: The price string
    :return: The digits in the price.
    """
    # Strip the price string.
    price = price.strip()
    # Remove the dollar sign from the price.
    price = price.replace('$', '')
    # Remove the rupee sign from the price.
    price = price.replace('रू', '')
    # Remove the comma from the price.
    price = price.replace(',', '')
    # Convert the price to float.
    price = float(price)
    return price
