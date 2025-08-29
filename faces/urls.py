from django.urls import path
from .views import EnrollView, RecognizeView, PeopleListView

urlpatterns = [
    path("enroll/", EnrollView.as_view()),
    path("recognize/", RecognizeView.as_view()),
    path("people/", PeopleListView.as_view()),
]
