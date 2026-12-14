from django.db import transaction
from django.db.models import F
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods

from events.models import Event
from .forms import OrderForm
from .models import Order


@require_http_methods(["GET", "POST"])
def create_order(request, event_id):
    event = get_object_or_404(Event, pk=event_id)
    form = OrderForm(request.POST if request.method == "POST" else None, event=event)
    if form.is_valid():
        order = form.save(commit=False)
        order.event = event
        # ตรวจสต็อกซ้ำในคำสั่ง UPDATE เพื่อรองรับการจองพร้อมกัน
        with transaction.atomic():
            reserved = Event.objects.filter(
                pk=event.pk, available_tickets__gte=order.quantity
            ).update(available_tickets=F("available_tickets") - order.quantity)
            if reserved:
                order.save()
                return redirect("order-success", order_id=order.pk)
        event.refresh_from_db()
        form.add_error("quantity", "จำนวนตั๋วที่เหลือไม่เพียงพอ")
    return render(request, "orders/create.html", {"event": event, "form": form})


def order_success(request, order_id):
    order = get_object_or_404(Order, pk=order_id)
    return render(request, "orders/success.html", {"order_id": order.pk})
