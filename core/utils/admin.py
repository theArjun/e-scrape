from django.contrib import admin
from django.contrib.humanize.templatetags.humanize import naturaltime
from django.shortcuts import redirect
from django.urls import reverse


class SingleObjectAdminMixin(object):
    """
    Admin class for models with a single object.
    """

    def has_add_permission(self, request):
        """
        Disable add permission.
        """
        return False

    def has_delete_permission(self, request, obj=None):
        """
        Disable delete permission.
        """
        return False

    def changelist_view(self, request, extra_context=None):
        """
        If we only have a single object redirect to it,
        otherwise display listing.
        """
        model = self.model
        if model.objects.all().count() > 1:
            return super().changelist_view(request)
        obj = model.load()
        return redirect(
            reverse(
                f'admin:{model._meta.app_label}_{model._meta.model_name}_change',
                args=(obj.id, )))


class EnhancedAdminMixin:

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Check if the model has the created field
        if hasattr(self.model, 'created'):
            self.date_hierarchy = 'created'

        if 'created' in self.list_display:
            remove_fields = ('created', )
            add_fields = ('_created', )
            self.list_display = tuple(field for field in self.list_display
                                      if field not in remove_fields)
            self.list_display = self.list_display + add_fields

        if 'modified' in self.list_display:
            remove_fields = ('modified', )
            add_fields = ('_modified', )
            self.list_display = tuple(field for field in self.list_display
                                      if field not in remove_fields)
            self.list_display = self.list_display + add_fields

    list_per_page = 10

    @admin.display(description='Created', ordering='created')
    def _created(self, obj):
        return naturaltime(obj.created) if hasattr(obj, 'created') else '-'

    @admin.display(description='Modified', ordering='modified')
    def _modified(self, obj):
        return naturaltime(obj.modified) if hasattr(obj, 'modified') else '-'

    def add_view(self, request, form_url='', extra_context=None):
        extra_context = extra_context or {}
        extra_context['show_save_and_add_another'] = False
        extra_context['show_save_and_continue'] = False
        return super().add_view(request, form_url, extra_context)

    def change_view(self, request, object_id, form_url='', extra_context=None):
        extra_context = extra_context or {}
        extra_context['show_save_and_add_another'] = False
        extra_context['show_save_and_continue'] = False
        return super().change_view(request, object_id, form_url, extra_context)

    def get_readonly_fields(self, request, obj=None):
        _readonly_fields = getattr(self, 'readonly_fields', [])
        if obj:

            if hasattr(obj, 'created'):
                _readonly_fields += ('created', )

            if hasattr(obj, 'modified'):
                _readonly_fields += ('modified', )

        return _readonly_fields
