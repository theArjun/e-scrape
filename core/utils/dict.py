def get_dict_value(var, key):

    if not hasattr(var, 'items'):
        return None
    for k, v in var.items():
        if k == key:
            return v
        elif isinstance(v, dict):
            return get_dict_value(v, key)
        elif isinstance(v, list):
            for d in v:
                return get_dict_value(d, key)


__all__ = [
    'get_dict_value',
]
