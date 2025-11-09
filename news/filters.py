from django_filters import FilterSet, DateFilter, CharFilter, ModelChoiceFilter
from django import forms
from .models import Post


class PostFilter(FilterSet):
    title = CharFilter(
        field_name='title',
        lookup_expr='icontains',
        label='Заголовок содержит',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Введите заголовок'})
    )

    # Явно определяем поля даты с понятными labels
    dataCreations_after = DateFilter(
        field_name='dataCreations',
        lookup_expr='gte',
        label='Дата создания (от)',
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control'})
    )

    dataCreations_before = DateFilter(
        field_name='dataCreations',
        lookup_expr='lte',
        label='Дата создания (до)',
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control'})
    )

    class Meta:
        model = Post
        fields = ['title', 'author', 'dataCreations_after', 'dataCreations_before']