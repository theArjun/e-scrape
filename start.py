import os
from pathlib import Path


APPS_MIGRATIONS_PATH = [
    'apps/users/migrations',
    'apps/scrape/migrations',
]

os.system('psql -U postgres -c "DROP DATABASE IF EXISTS ecommerce_scrape;"')
os.system('psql -U postgres -c "CREATE DATABASE ecommerce_scrape;"')

# for path in APPS_MIGRATIONS_PATH:
#     directory = Path(path)
#     for file in directory.iterdir():
#         if file.is_file():
#             file.unlink()

os.system('python manage.py makemigrations users scrape')
os.system('python manage.py migrate')
os.system('python manage.py runscript seed')
os.system('python manage.py runserver')
