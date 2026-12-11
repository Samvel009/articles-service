from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import ArticleForm
from .models import Article


def article_list(request):
    articles = Article.objects.all()
    return render(request, 'articles/article_list.html', {'articles': articles})


def article_create(request):
    if request.method == 'POST':
        form = ArticleForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Публикация успешно создана.')
            return redirect('articles:list')
    else:
        form = ArticleForm()

    return render(request, 'articles/article_form.html', {
        'form': form,
        'page_title': 'Новая публикация',
        'submit_label': 'Опубликовать',
    })


def article_edit(request, pk):
    article = get_object_or_404(Article, pk=pk)

    if request.method == 'POST':
        form = ArticleForm(request.POST, instance=article)
        if form.is_valid():
            form.save()
            messages.success(request, 'Изменения сохранены.')
            return redirect('articles:list')
    else:
        form = ArticleForm(instance=article)

    return render(request, 'articles/article_form.html', {
        'form': form,
        'page_title': 'Редактирование публикации',
        'submit_label': 'Сохранить изменения',
        'article': article,
    })


@require_POST
def article_delete(request, pk):
    article = get_object_or_404(Article, pk=pk)
    article.delete()
    messages.success(request, 'Публикация удалена.')
    return redirect('articles:list')
