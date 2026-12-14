from django import forms

from .models import Order


class OrderForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ["customer_email", "quantity"]
        labels = {"customer_email": "อีเมล", "quantity": "จำนวนตั๋ว"}

    def __init__(self, *args, event, **kwargs):
        super().__init__(*args, **kwargs)
        self.event = event
        self.fields["quantity"].widget.attrs["min"] = 1

    def clean_quantity(self):
        quantity = self.cleaned_data["quantity"]
        if quantity < 1:
            raise forms.ValidationError("กรุณาจองอย่างน้อย 1 ใบ")
        if quantity > self.event.available_tickets:
            raise forms.ValidationError("จำนวนตั๋วที่เหลือไม่เพียงพอ")
        return quantity
