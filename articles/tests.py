import json

from django.test import TestCase
from django.urls import reverse

from .models import Article


class ArticlePageTests(TestCase):
    def test_article_list_page_loads(self):
        response = self.client.get(reverse('articles:list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Публикации')

    def test_create_article_from_form(self):
        response = self.client.post(reverse('articles:create'), {
            'title': 'Тестовая статья',
            'content': 'Текст публикации',
        })
        self.assertRedirects(response, reverse('articles:list'))
        self.assertTrue(Article.objects.filter(title='Тестовая статья').exists())

    def test_edit_article_from_form(self):
        article = Article.objects.create(title='Старый заголовок', content='Текст')
        response = self.client.post(reverse('articles:edit', args=[article.pk]), {
            'title': 'Новый заголовок',
            'content': 'Обновлённый текст',
        })
        self.assertRedirects(response, reverse('articles:list'))
        article.refresh_from_db()
        self.assertEqual(article.title, 'Новый заголовок')

    def test_delete_article_from_form(self):
        article = Article.objects.create(title='На удаление', content='Текст')
        response = self.client.post(reverse('articles:delete', args=[article.pk]))
        self.assertRedirects(response, reverse('articles:list'))
        self.assertFalse(Article.objects.filter(pk=article.pk).exists())


class ArticleApiTests(TestCase):
    def json_post(self, url, payload):
        return self.client.post(
            url,
            data=json.dumps(payload),
            content_type='application/json',
        )

    def test_api_list_returns_json(self):
        Article.objects.create(title='API статья', content='Текст')
        response = self.client.get(reverse('articles:api-list'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()[0]['title'], 'API статья')

    def test_api_create_article(self):
        response = self.json_post(reverse('articles:api-list'), {
            'title': 'Создано через API',
            'content': 'Содержимое',
        })
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()['title'], 'Создано через API')

    def test_api_retrieve_article(self):
        article = Article.objects.create(title='Одна статья', content='Текст')
        response = self.client.get(reverse('articles:api-detail', args=[article.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['id'], article.pk)

    def test_api_update_article(self):
        article = Article.objects.create(title='До', content='Старый текст')
        response = self.client.put(
            reverse('articles:api-detail', args=[article.pk]),
            data=json.dumps({'title': 'После', 'content': 'Новый текст'}),
            content_type='application/json',
        )
        self.assertEqual(response.status_code, 200)
        article.refresh_from_db()
        self.assertEqual(article.title, 'После')

    def test_api_patch_article(self):
        article = Article.objects.create(title='Оставить', content='Старый текст')
        response = self.client.patch(
            reverse('articles:api-detail', args=[article.pk]),
            data=json.dumps({'content': 'Новый текст'}),
            content_type='application/json',
        )
        self.assertEqual(response.status_code, 200)
        article.refresh_from_db()
        self.assertEqual(article.title, 'Оставить')
        self.assertEqual(article.content, 'Новый текст')

    def test_api_delete_article(self):
        article = Article.objects.create(title='Удалить', content='Текст')
        response = self.client.delete(reverse('articles:api-detail', args=[article.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Article.objects.filter(pk=article.pk).exists())

    def test_api_missing_article_returns_404(self):
        response = self.client.get(reverse('articles:api-detail', args=[99999]))
        self.assertEqual(response.status_code, 404)
