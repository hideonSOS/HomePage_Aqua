from django.urls import path

from .views import beginner

app_name = 'beginner'

urlpatterns = [
    path('', beginner, name='beginner'),
]
