from django import forms

from .models import Article


class ArticleForm(forms.ModelForm):
    class Meta:
        model = Article
        fields = ['title', 'content']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Например, Моя первая публикация',
                'maxlength': 200,
                'autofocus': True,
            }),
            'content': forms.Textarea(attrs={
                'class': 'form-control form-control--textarea',
                'placeholder': 'Напишите текст публикации...',
                'rows': 12,
            }),
        }
        help_texts = {
            'title': 'Не более 200 символов.',
            'content': 'Основной текст вашей публикации.',
        }
