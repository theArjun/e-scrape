from django.contrib import admin
from django.urls import path


title = 'E-Scrape'
admin.site.site_header = title
admin.site.site_title = title
admin.site.index_title = f'Welcome to the {title} Admin Panel'

urlpatterns = [
    path('', admin.site.urls),
]
