from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.humanize.templatetags.humanize import naturaltime
from django.shortcuts import redirect
from django.urls import reverse

from fsm_admin.mixins import FSMTransitionMixin

from core.utils.admin import EnhancedAdminMixin

from .models import User


@admin.register(User)
class UserAdmin(FSMTransitionMixin, EnhancedAdminMixin, BaseUserAdmin):

    fsm_field = [
        'status',
    ]

    list_display = (
        'username',
        'full_name',
        'joined_at',
    )

    list_filter = (
        'is_staff',
        'is_active',
        'is_superuser',
        'date_joined',
    )

    search_fields = (
        'username',
        'first_name',
        'last_name',
    )

    fieldsets = (
        (None, {
            'fields': (
                'username',
                'password',
            )
        }),
        (
            'Personal info',
            {
                'fields': (
                    'first_name',
                    'last_name',
                    'email',
                    'date_of_birth',
                    'gender',
                    'display_picture',
                    'status',
                )
            },
        ),
        (
            'Important dates',
            {
                'fields': (
                    'last_login',
                    'date_joined',
                )
            },
        ),
        (
            'Permissions',
            {
                'fields': (
                    'is_active',
                    'is_staff',
                    'is_superuser',
                )
            },
        ),
        (
            'Roles',
            {
                'fields': ('groups', ),
            },
        ),
    )

    readonly_fields = (
        'last_login',
        'date_joined',
        'status',
    )

    @admin.display(description='Name', ordering='first_name')
    def full_name(self, obj):
        """Return the user's full name."""
        return obj.get_full_name()

    @admin.display(description='Joined At', ordering='date_joined')
    def joined_at(self, obj):
        """Return the user's joined at date."""
        return naturaltime(obj.date_joined)

    def get_queryset(self, request):
        """
        Return the queryset for the admin.
        """
        qs = super().get_queryset(request)
        return qs if request.user.is_superuser else qs.filter(
            id=request.user.id)

    def changelist_view(self, request, extra_context=None):
        user = request.user
        if user.is_superuser:
            return super().changelist_view(request)
        model = self.model
        return redirect(
            reverse(
                f'admin:{model._meta.app_label}_{model._meta.model_name}_change',
                args=(user.id, )))
