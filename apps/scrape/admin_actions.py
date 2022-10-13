from django.contrib import admin

from .logics import search_product


@admin.action(description='Search across Amazon')
def search_across_amazon(modeladmin, request, queryset):
    for search_query in queryset:
        search_product('amazon', search_query.query)
    modeladmin.message_user(request, 'Search across Amazon initiated')


@admin.action(description='Search across Daraz')
def search_across_daraz(modeladmin, request, queryset):
    for search_query in queryset:
        search_product('daraz', search_query.query)
    modeladmin.message_user(request, 'Search across Daraz initiated')


@admin.action(description='Search across Sastodeal')
def search_across_sastodeal(modeladmin, request, queryset):
    for search_query in queryset:
        search_product('sastodeal', search_query.query)
    modeladmin.message_user(request, 'Search across Sastodeal initiated')


@admin.action(description='Search across Bizbazar')
def search_across_bizbazar(modeladmin, request, queryset):
    for search_query in queryset:
        search_product('bizbazar', search_query.query)
    modeladmin.message_user(request, 'Search across Bizbazar initiated')


@admin.action(description='Merge selected')
def merge_selected(modeladmin, request, queryset):
    if queryset.count() > 1:
        queryset.first().merge_with_other_query(queryset[1:])
        modeladmin.message_user(request, 'Merged successfully')
    else:
        modeladmin.message_user(request, 'Please select more than one query')
