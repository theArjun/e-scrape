# from django.contrib import admin
from django.urls import (
    include,
    path,
)

from baton.autodiscover import admin


title = 'E-Scrape'
admin.site.site_header = title
admin.site.site_title = title
admin.site.index_title = f'{title} Dashboard'

urlpatterns = [
    path('baton/', include('baton.urls')),
    path('scrape/', include('scrape.urls', namespace='scrape')),
    path('', admin.site.urls),
]
