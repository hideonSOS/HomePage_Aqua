from django.urls import path
from django.views.generic import TemplateView

app_name = 'beginner'

urlpatterns = [
    path('', TemplateView.as_view(template_name='beginner/beginner.html'), name='beginner'),
]
