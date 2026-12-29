from django import forms
from django.core.exceptions import ValidationError
from django.utils import timezone
from .models import Booking, Menu


class BookingForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = ["name", "guest", "date", "menu_item"]
        labels = {
            "name": "Nombre de la reserva",
            "guest": "Número de comensales",
            "date": "Fecha de la reserva",
            "menu_item": "Menú (opcional)",
        }
        widgets = {
            "name": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Tu nombre",
                "autocomplete": "name",
            }),
            "guest": forms.NumberInput(attrs={
                "class": "form-control",
                "min": 1,
                "max": 50,
            }),
            "date": forms.DateInput(format="%Y-%m-%d", attrs={
                "class": "form-control",
                "type": "date",
                "min": timezone.localdate().isoformat(),
            }),
            "menu_item": forms.Select(attrs={
                "class": "form-select",
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["menu_item"].queryset = Menu.objects.order_by("title")
        self.fields["menu_item"].required = False
        self.fields["menu_item"].empty_label = "Selecciona un menú (opcional)"

    def clean_guest(self):
        guest = self.cleaned_data["guest"]
        if guest < 1:
            raise ValidationError("El número de comensales debe ser al menos 1.")
        return guest

    def clean_date(self):
        date = self.cleaned_data["date"]
        if date < timezone.localdate():
            raise ValidationError("La fecha de la reserva no puede ser en el pasado.")
        return date
