"""A small JSON API for articles.

This educational API is intentionally public and has no authentication.
Add authentication and permissions before exposing it to the internet.
"""
import json

from django.http import HttpResponseNotAllowed, JsonResponse
from django.views.decorators.csrf import csrf_exempt

from .forms import ArticleForm
from .models import Article


def serialize_article(article):
    return {
        'id': article.pk,
        'title': article.title,
        'content': article.content,
        'created_at': article.created_at.isoformat(),
        'updated_at': article.updated_at.isoformat(),
    }


def parse_json_body(request):
    try:
        payload = json.loads(request.body.decode('utf-8'))
    except (UnicodeDecodeError, json.JSONDecodeError):
        return None
    return payload if isinstance(payload, dict) else None


def validation_errors(form):
    return {
        field: [str(error) for error in errors]
        for field, errors in form.errors.items()
    }


@csrf_exempt
def articles_api(request, pk=None):
    """Collection endpoint and single-article endpoint."""
    if request.method == 'GET':
        if pk is None:
            articles = Article.objects.all()
            return JsonResponse([serialize_article(item) for item in articles], safe=False)

        article = Article.objects.filter(pk=pk).first()
        if article is None:
            return JsonResponse({'error': 'Статья не найдена.'}, status=404)
        return JsonResponse(serialize_article(article))

    if request.method == 'POST' and pk is None:
        payload = parse_json_body(request)
        if payload is None:
            return JsonResponse({'error': 'Ожидается корректный JSON-объект.'}, status=400)

        form = ArticleForm(payload)
        if not form.is_valid():
            return JsonResponse({'errors': validation_errors(form)}, status=400)

        article = form.save()
        return JsonResponse(serialize_article(article), status=201)

    if request.method in {'PUT', 'PATCH'} and pk is not None:
        article = Article.objects.filter(pk=pk).first()
        if article is None:
            return JsonResponse({'error': 'Статья не найдена.'}, status=404)

        payload = parse_json_body(request)
        if payload is None:
            return JsonResponse({'error': 'Ожидается корректный JSON-объект.'}, status=400)

        # PUT expects the complete resource; PATCH keeps omitted fields unchanged.
        if request.method == 'PATCH':
            payload = {
                'title': payload.get('title', article.title),
                'content': payload.get('content', article.content),
            }

        form = ArticleForm(payload, instance=article)
        if not form.is_valid():
            return JsonResponse({'errors': validation_errors(form)}, status=400)

        article = form.save()
        return JsonResponse(serialize_article(article))

    if request.method == 'DELETE' and pk is not None:
        article = Article.objects.filter(pk=pk).first()
        if article is None:
            return JsonResponse({'error': 'Статья не найдена.'}, status=404)
        article.delete()
        return JsonResponse({'message': 'Статья успешно удалена.'})

    return HttpResponseNotAllowed(['GET', 'POST', 'PUT', 'PATCH', 'DELETE'])
