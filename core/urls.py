# from django.contrib import admin
from django.urls import (
    include,
    path,
)

from baton.autodiscover import admin


title = 'E-Scrape'
admin.site.site_header = title
admin.site.site_title = title
admin.site.index_title = f'Welcome to the {title} Admin Panel'

urlpatterns = [
    path('baton/', include('baton.urls')),
    path('', admin.site.urls),
]
