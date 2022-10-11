class QueryNotProvided(Exception):

    def __init__(self, message):
        self.message = message


__all__ = [
    'QueryNotProvided',
]
