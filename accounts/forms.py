
from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import User, HotelAdminRequest
from hotels.models import Hotel, HotelAdmin


class UserRegisterForm(UserCreationForm):

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email', 'phone_number']
        labels = {'username': 'Username', 'first_name': 'First name', 'last_name': 'Last name', 'email': 'Email address', 'phone_number': 'Phone number'}


class ProfileForm(forms.ModelForm):

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email', 'phone_number']
        labels = {'username': 'Username', 'first_name': 'First name', 'last_name': 'Last name', 'email': 'Email address', 'phone_number': 'Phone number'}


class HotelAdminRequestForm(forms.ModelForm):

    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user')
        super().__init__(*args, **kwargs)

    class Meta:
        model = HotelAdminRequest
        fields = ['hotel']
        labels = {'hotel': 'Property'}

    def clean_hotel(self):
        hotel = self.cleaned_data['hotel']

        # بررسی درخواست در انتظار
        if HotelAdminRequest.objects.filter(
            user=self.user,
            hotel=hotel,
            status=HotelAdminRequest.Status.PENDING
        ).exists():
            raise forms.ValidationError(
                'You already have a pending request for this property.'
            )

        # بررسی مدیر بودن کاربر
        if HotelAdmin.objects.filter(
            user=self.user,
            hotel=hotel,
            is_active=True
        ).exists():
            raise forms.ValidationError(
                'You are already an active manager of this property.'
            )

        return hotel


class HotelAdminReviewForm(forms.ModelForm):

    status = forms.ChoiceField(
        choices=[
            (HotelAdminRequest.Status.APPROVED, 'Approve request'),
            (HotelAdminRequest.Status.REJECTED, 'Decline request'),
        ],
        label='Request decision'
    )

    class Meta:
        model = HotelAdminRequest
        fields = ['status', 'admin_note']
        labels = {'status': 'Decision', 'admin_note': 'Private note'}
