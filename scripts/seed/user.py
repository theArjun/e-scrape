from django.contrib.auth import get_user_model

from decouple import config
from yaspin import yaspin


User = get_user_model()


def create_superuser():
    with yaspin(text="Create Superuser", color="cyan") as spinner:
        username = config('DEFAULT_USERNAME', cast=str, default='9817147125')
        if not User.objects.filter(username=username).exists():
            email = 'arjun@bizbazar.com'
            password = 'pass'
            first_name = 'Arjun'
            last_name = 'Adhikari'

            User.objects.create_superuser(username=username,
                                          email=email,
                                          password=password,
                                          first_name=first_name,
                                          last_name=last_name)
            spinner.ok()
        else:
            spinner.fail()


def create_bot():
    with yaspin(text="Create Bot user", color="cyan") as spinner:
        username = 'bot'
        if not User.objects.filter(username=username).exists():
            email = 'bot@bizbazar.com'
            password = 'pass'
            first_name = 'Bizbazar'
            last_name = 'Bot'

            User.objects.create_superuser(username=username,
                                          email=email,
                                          password=password,
                                          first_name=first_name,
                                          last_name=last_name,
                                          is_superuser=True)
            spinner.ok()
        else:
            spinner.fail()


__all__ = [
    'create_superuser',
    'create_bot',
]
