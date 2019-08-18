from django.urls import path

from .views import ResultView


app_name = "challenge"

urlpatterns = [
    path('result/', ResultView.as_view()),
]

