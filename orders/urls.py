from django.urls import path
from django.views.generic import RedirectView

from . import views

urlpatterns = [
    path("create/", RedirectView.as_view(pattern_name="event-home"), name="order-create"),
    path("create/<int:event_id>/", views.create_order, name="order-create"),
    path("success/<int:order_id>/", views.order_success, name="order-success"),
]
