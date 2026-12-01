from django import forms
from django.utils import timezone
from .models import Hotel, HotelImage, HotelRegistrationRequest


class HotelRegistrationRequestForm(forms.ModelForm):
    class Meta:
        model = HotelRegistrationRequest
        fields = ['name', 'city', 'address', 'description']
        labels = {'name': 'Property name', 'city': 'City', 'address': 'Address', 'description': 'About this property'}
        widgets = {'description': forms.Textarea(attrs={'rows': 4})}


class HotelRegistrationReviewForm(forms.ModelForm):
    status = forms.ChoiceField(choices=[('approved', 'Approve'), ('rejected', 'Decline')])

    class Meta:
        model = HotelRegistrationRequest
        fields = ['status', 'admin_note']
        labels = {'status': 'Decision', 'admin_note': 'Private note'}


class HotelProfileForm(forms.ModelForm):
    class Meta:
        model = Hotel
        fields = ['name', 'city', 'address', 'description', 'cover_image']
        labels = {'name': 'Property name', 'city': 'City', 'address': 'Address', 'description': 'Description', 'cover_image': 'Cover photograph'}
        widgets = {'description': forms.Textarea(attrs={'rows': 5})}


class HotelImageForm(forms.ModelForm):
    class Meta:
        model = HotelImage
        fields = ['image', 'caption', 'sort_order']
        labels = {'image': 'Photograph', 'caption': 'Caption', 'sort_order': 'Display order'}


class HotelSearchForm(forms.Form):
    q = forms.CharField(required=False)
    check_in = forms.DateField(required=False, widget=forms.DateInput(attrs={'type': 'date'}))
    check_out = forms.DateField(required=False, widget=forms.DateInput(attrs={'type': 'date'}))
    guests = forms.IntegerField(required=False, min_value=1, initial=2)
    rooms_count = forms.IntegerField(required=False, min_value=1, initial=1)

    def clean(self):
        data = super().clean()
        start, end = data.get('check_in'), data.get('check_out')
        if start and start < timezone.localdate():
            self.add_error('check_in', 'Check-in cannot be in the past.')
        if bool(start) != bool(end):
            raise forms.ValidationError('Choose both check-in and check-out dates.')
        if start and end and end <= start:
            self.add_error('check_out', 'Check-out must be after check-in.')
        return data
