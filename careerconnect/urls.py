from django.contrib import admin
from django.urls import path, include  # <-- include import garna naparera ni huncha, tara yo line mathi cha
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('core.urls')),  # <-- Yo line chai main ho, root URL lai core app ma pathaucha
]

# Media files serve garne (development ma)
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)