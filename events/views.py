from django.views.generic import DetailView, ListView

from .models import Event


class EventListView(ListView):
    template_name = "events/event_list.html"
    context_object_name = "events"
    queryset = Event.objects.select_related("category").order_by("pk")


class EventDetailView(DetailView):
    queryset = Event.objects.select_related("category")
