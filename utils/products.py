import pandas as pd


def get_products_list(sheet_name, file_name):
    """
    It reads the Excel file and returns a list of products that are not read

    :param sheet_name: The name of the sheet in the Excel file
    :param file_name: The name of the Excel file
    :return: A list of products
    """
    # Load a Excel file
    xl = pd.ExcelFile(file_name)
    df = xl.parse(sheet_name)
    # Iterate over the product name and is_done column
    products = []
    for index, row in df.iterrows():
        # Parse integer from is_done column
        try:
            is_done = int(row.get('is_done', 0))
        except ValueError:
            continue
        # If the product is not read, then mark it as read
        if is_done == 0:
            products.append(row['Product'])
        else:
            continue
    return products
