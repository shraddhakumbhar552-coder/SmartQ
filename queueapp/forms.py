from django import forms
from .models import QueueToken


class TokenForm(forms.ModelForm):
    class Meta:
        model = QueueToken
        fields = ("service", "description")
        widgets = {
            "service": forms.Select(attrs={"class": "form-select mb-3"}),
            "description": forms.TextInput(attrs={
                "class": "form-control mb-3",
                "placeholder": "Optional details (urgent requests are prioritised)",
                "maxlength": 250,
            }),
        }
