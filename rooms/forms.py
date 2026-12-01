
from django import forms
from django.utils import timezone
from .models import RoomType


class RoomTypeForm(forms.ModelForm):

    class Meta:
        model = RoomType

        fields = ['title', 'capacity', 'price_per_night', 'features', 'quantity']
        labels = {'title': 'Room type name', 'capacity': 'Guest capacity', 'price_per_night': 'Price per night', 'features': 'Room features', 'quantity': 'Total rooms'}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.setdefault('class', 'form-control')


class RoomSearchForm(forms.Form):

    city = forms.CharField(
        required=False,
        label='City'
    )

    capacity = forms.IntegerField(
        required=False,
        min_value=1,
        label='Minimum guest capacity'
    )

    min_price = forms.DecimalField(
        required=False,
        min_value=0,
        label='Minimum nightly price'
    )

    max_price = forms.DecimalField(
        required=False,
        min_value=0,
        label='Maximum nightly price'
    )

    check_in = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'type': 'date'}),
        label='Check-in'
    )

    check_out = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'type': 'date'}),
        label='Check-out'
    )

    rooms_count = forms.IntegerField(
        required=False,
        min_value=1,
        initial=1,
        label='Rooms required'
    )

    def clean(self):

        cleaned_data = super().clean()

        check_in = cleaned_data.get('check_in')
        check_out = cleaned_data.get('check_out')

        min_price = cleaned_data.get('min_price')
        max_price = cleaned_data.get('max_price')

        if check_in and check_in < timezone.localdate():
            self.add_error('check_in', 'Check-in cannot be in the past.')

        if check_in and check_out and check_out <= check_in:
            self.add_error(
                'check_out',
                'Check-out must be after check-in.'
            )

        if bool(check_in) != bool(check_out):
            raise forms.ValidationError(
                'Choose both check-in and check-out dates.'
            )

        if min_price is not None and max_price is not None:
            if max_price < min_price:
                self.add_error(
                    'max_price',
                    'Maximum price must be greater than or equal to minimum price.'
                )

        return cleaned_data
