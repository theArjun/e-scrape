from enum import Enum

from django.contrib.auth.models import (
    AbstractUser,
    Group,
)
from django.db import models
from django.utils.translation import gettext_lazy as _
from django_fsm import FSMField
from model_utils.models import TimeStampedModel


class UserStatus(Enum):
    ACTIVE = 'ACTIVE'
    SUSPENDED = 'SUSPENDED'

    def __str__(self):
        return self.value


class User(TimeStampedModel, AbstractUser):

    class Gender(models.TextChoices):
        NS = 'NS', _('Not Specified')
        MALE = 'MALE', 'Male'
        FEMALE = 'FEMALE', 'Female'
        OTHER = 'OTHER', 'Other'

    is_stakeholder = models.BooleanField(
        'Stakeholder status',
        default=False,
        help_text='Designates whether the user is a stakeholder.')
    creation_mode = models.CharField(
        max_length=10,
        choices=[('MANUAL', 'Manual'), ('AUTO', 'Auto')],
        default='MANUAL',
        help_text=
        'Designates whether the user was created manually or automatically.')
    display_picture = models.ImageField(upload_to='users/',
                                        blank=True,
                                        null=True,
                                        help_text='User Display Picture')
    remarks = models.TextField(
        blank=True,
        null=True,
        verbose_name='Remarks',
        help_text='Write some remarks during suspension action.')
    gender = models.CharField(
        _('Gender'),
        max_length=10,
        choices=Gender.choices,
        default=Gender.NS,
        help_text='Specifies the gender of the user')
    city = models.CharField(_('City'), max_length=255, blank=True, null=True)
    is_deleted = models.BooleanField(
        'Is Deleted ?',
        default=False,
        help_text='Designates whether the user is soft deleted.',
    )
    status = FSMField(default=UserStatus.ACTIVE.value,
                      protected=True,
                      verbose_name='Status')
    date_of_birth = models.DateField(
        _('Date of Birth'),
        blank=True,
        null=True,
        help_text='Specifies the date of birth of the user')

    class Meta:
        verbose_name = 'User'
        verbose_name_plural = 'Users'
        ordering = ('first_name', 'last_name')

    def __str__(self):
        return self.get_full_name()

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)

    @property
    def has_remarks(self):
        return self.remarks is not None and self.remarks != ''

    @classmethod
    def get_bot(cls):
        """
        It returns the bot user
        :return: The bot user
        """
        try:
            return cls.objects.get(username='bot')
        except cls.DoesNotExist:
            return None


class Role(Group):
    # Role is a proxy for Group, and it has a custom verbose name.
    class Meta:
        proxy = True
        verbose_name = 'Role'
        verbose_name_plural = 'Roles'


__all__ = [
    'User',
    'Role',
]
