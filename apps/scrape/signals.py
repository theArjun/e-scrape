from django.db.models.signals import pre_save
from django.dispatch import receiver

from .models import Product


@receiver(pre_save, sender=Product)
def update_price_history(sender, instance, **kwargs):
    if instance.pk is None:
        return
    previous = sender.objects.get(pk=instance.pk)
    if previous.price != instance.price:
        instance.update_price_history(price_changed=True)
