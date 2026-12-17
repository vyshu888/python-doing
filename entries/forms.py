from django import forms

from .models import Entry


class EntrySearchForm(forms.Form):
    date = forms.DateField(
        required=False,
        label="Find entries by date",
        widget=forms.DateInput(
            attrs={"type": "date"},
            format="%Y-%m-%d",
        ),
    )


class EntryForm(forms.ModelForm):
    class Meta:
        model = Entry
        fields = ["title", "entry_date", "content"]
        widgets = {
            "title": forms.TextInput(attrs={
                "placeholder": "Give this day a title",
                "autofocus": True,
            }),
            "entry_date": forms.DateInput(
                attrs={"type": "date"},
                format="%Y-%m-%d",
            ),
            "content": forms.Textarea(attrs={
                "rows": 10,
                "placeholder": "What would you like to remember?",
            }),
        }