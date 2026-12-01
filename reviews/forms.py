from django import forms
from .models import Review


class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ['rating', 'comment']
        labels = {'rating': 'Your rating', 'comment': 'Your review'}
        widgets = {
            'rating': forms.Select(choices=[(1, '1 — Poor'), (2, '2 — Fair'), (3, '3 — Good'), (4, '4 — Very good'), (5, '5 — Excellent')]),
            'comment': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Share a few words about your stay...'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.setdefault('class', 'form-control')
