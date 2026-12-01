from django import forms
from .models import Discount


class DiscountForm(forms.ModelForm):
    discount_type = forms.ChoiceField(choices=[('percentage', 'Percentage'), ('fixed', 'Fixed amount')])

    class Meta:
        model = Discount
        fields = ['code', 'discount_type', 'value', 'valid_from', 'valid_until', 'usage_limit', 'is_active']
        labels = {'code': 'Discount code', 'discount_type': 'Discount type', 'value': 'Discount value', 'valid_from': 'Valid from', 'valid_until': 'Valid until', 'usage_limit': 'Usage limit', 'is_active': 'Active'}
        widgets = {
            'valid_from': forms.DateTimeInput(attrs={'type': 'datetime-local'}, format='%Y-%m-%dT%H:%M'),
            'valid_until': forms.DateTimeInput(attrs={'type': 'datetime-local'}, format='%Y-%m-%dT%H:%M'),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.setdefault('class', 'form-control')
