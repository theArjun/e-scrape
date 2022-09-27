psql -U postgres -c "DROP DATABASE IF EXISTS ecommerce_scrape;"
psql -U postgres -c "CREATE DATABASE ecommerce_scrape;"
rmdir /s /q apps\users\migrations apps\scrape\migrations
python manage.py makemigrations users scrape
python manage.py migrate
python manage.py runscript seed
python manage.py runserver 0.0.0.0:8000
