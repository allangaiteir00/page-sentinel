"""Forms do app monitors."""
from __future__ import annotations

from django import forms

from apps.monitors.models import Monitor


class MonitorForm(forms.ModelForm):
    """Formulário de criação e edição de Monitor."""

    class Meta:
        model = Monitor
        fields = ["url", "name", "interval_seconds", "mode"]
        widgets = {
            "url": forms.URLInput(attrs={
                "class": "form-input",
                "placeholder": "https://exemplo.com",
                "autofocus": True,
            }),
            "name": forms.TextInput(attrs={
                "class": "form-input",
                "placeholder": "Nome amigável (opcional)",
            }),
            "interval_seconds": forms.NumberInput(attrs={
                "class": "form-input",
                "min": 30,
                "step": 30,
            }),
            "mode": forms.RadioSelect(attrs={"class": "mode-radio"}),
        }
        labels = {
            "url": "URL do site",
            "name": "Nome",
            "interval_seconds": "Intervalo de monitoramento (segundos)",
            "mode": "Modo de monitoramento",
        }
        help_texts = {
            "interval_seconds": "Mínimo: 30 segundos. Ex: 60 = 1 minuto, 3600 = 1 hora.",
        }

    def clean_interval_seconds(self) -> int:
        value = self.cleaned_data.get("interval_seconds", 0)
        if value < 30:
            raise forms.ValidationError("O intervalo mínimo é de 30 segundos.")
        return value
