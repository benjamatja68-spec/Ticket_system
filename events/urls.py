from django.urls import path

from .views import EventDetailView, EventListView

urlpatterns = [
    path("", EventListView.as_view(), name="event-home"),
    path("events/", EventListView.as_view(), name="home"),
    path("events/<int:pk>/", EventDetailView.as_view(), name="event-detail"),
]
