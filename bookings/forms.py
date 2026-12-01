from django import forms
from django.utils import timezone
from .models import Booking
from .services import available_room_count


class BookingForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = ['check_in', 'check_out', 'guests', 'rooms_count']
        labels = {'check_in': 'Check-in date', 'check_out': 'Check-out date', 'guests': 'Number of guests', 'rooms_count': 'Number of rooms'}
        widgets = {
            'check_in': forms.DateInput(attrs={'type': 'date'}),
            'check_out': forms.DateInput(attrs={'type': 'date'}),
        }

    def __init__(self, *args, room_type=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.room_type = room_type
        for field in self.fields.values():
            field.widget.attrs.setdefault('class', 'form-control')

    def clean(self):
        data = super().clean()
        start, end = data.get('check_in'), data.get('check_out')
        guests, count = data.get('guests'), data.get('rooms_count')
        if not all([start, end, guests, count]):
            return data
        if start < timezone.localdate():
            self.add_error('check_in', 'Check-in cannot be in the past.')
        if end <= start:
            self.add_error('check_out', 'Check-out must be after check-in.')
            return data
        if not self.room_type:
            return data
        capacity = self.room_type.capacity * count
        if guests > capacity:
            self.add_error('guests', f'The selected rooms can accommodate up to {capacity} guests.')
        available = available_room_count(self.room_type, start, end)
        if count > available:
            self.add_error('rooms_count', f'Only {available} room(s) are available for these dates.')
        return data


class BookingStatusForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = ['status']
        widgets = {'status': forms.Select(attrs={'class': 'form-control'})}
