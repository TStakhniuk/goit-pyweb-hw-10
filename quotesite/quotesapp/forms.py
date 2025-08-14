from django import forms
from django.forms import ModelForm, CharField, TextInput, Textarea
from .models import Author, Quote, Tag


class AuthorForm(ModelForm):
    fullname = CharField(min_length=3, max_length=100, required=True, widget=TextInput())
    born_date = CharField(max_length=50, required=True, widget=TextInput())
    born_location = CharField(max_length=150, required=True, widget=TextInput())
    description = CharField(required=True, widget=Textarea())

    class Meta:
        model = Author
        fields = ['fullname', 'born_date', 'born_location', 'description']


class QuoteForm(ModelForm):
    tags = CharField(required=False, widget=Textarea())  # tags separated by commas
    author = forms.ModelChoiceField(
        queryset=Author.objects.all().order_by('fullname'),
        empty_label="-- Select an author --",
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    quote = CharField(min_length=5, max_length=1000, required=True, widget=Textarea())

    class Meta:
        model = Quote
        fields = ['tags', 'author', 'quote']
