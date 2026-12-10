from django.test import TestCase
from django.urls import reverse

from .forms import CategoryForm, TaskForm
from .models import Category, Task


class ModelTests(TestCase):
    def test_category_and_task_str_and_url(self):
        category = Category.objects.create(name='Study', color='#10b981')
        task = Task.objects.create(
            title='Learn Django Models',
            description='Practice ForeignKey and TextChoices',
            category=category,
            priority=Task.Priority.HIGH,
        )

        self.assertEqual(str(category), 'Study')
        self.assertEqual(str(task), 'Learn Django Models')
        self.assertEqual(task.get_absolute_url(), f'/tasks/{task.pk}/')
        self.assertEqual(category.tasks.count(), 1)


class FormTests(TestCase):
    def test_task_form_rejects_short_title(self):
        form = TaskForm(data={'title': 'Hi', 'priority': Task.Priority.LOW})
        self.assertFalse(form.is_valid())
        self.assertIn('title', form.errors)

    def test_category_form_rejects_short_name(self):
        form = CategoryForm(data={'name': 'A', 'color': '#2563eb'})
        self.assertFalse(form.is_valid())
        self.assertIn('name', form.errors)


class ViewTests(TestCase):
    def setUp(self):
        self.study = Category.objects.create(name='Study', color='#2563eb')
        self.personal = Category.objects.create(name='Personal', color='#f59e0b')
        self.task1 = Task.objects.create(
            title='Build Django App',
            description='Use CBVs and FBVs',
            category=self.study,
            priority=Task.Priority.HIGH,
        )
        self.task2 = Task.objects.create(
            title='Buy Groceries',
            category=self.personal,
            is_completed=True,
        )

    def test_task_list_and_filters(self):
        response = self.client.get(reverse('tasks:list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Build Django App')
        self.assertContains(response, 'Buy Groceries')

        filtered = self.client.get(reverse('tasks:list'), {'q': 'Django', 'status': 'pending'})
        self.assertContains(filtered, 'Build Django App')
        self.assertNotContains(filtered, 'Buy Groceries')

        by_category = self.client.get(reverse('tasks:list'), {'category': self.personal.pk})
        self.assertContains(by_category, 'Buy Groceries')
        self.assertNotContains(by_category, 'Build Django App')

    def test_create_update_toggle_and_delete_task(self):
        create_res = self.client.post(
            reverse('tasks:create'),
            {
                'title': 'Write Unit Tests',
                'description': 'Cover views and forms',
                'category': self.study.pk,
                'priority': Task.Priority.MEDIUM,
                'is_completed': False,
            },
            follow=True,
        )
        self.assertEqual(create_res.status_code, 200)
        new_task = Task.objects.get(title='Write Unit Tests')

        detail_res = self.client.get(reverse('tasks:detail', kwargs={'pk': new_task.pk}))
        self.assertEqual(detail_res.status_code, 200)

        update_res = self.client.post(
            reverse('tasks:update', kwargs={'pk': new_task.pk}),
            {
                'title': 'Write Comprehensive Tests',
                'description': 'Updated description',
                'category': self.study.pk,
                'priority': Task.Priority.HIGH,
                'is_completed': False,
            },
            follow=True,
        )
        self.assertEqual(update_res.status_code, 200)
        new_task.refresh_from_db()
        self.assertEqual(new_task.title, 'Write Comprehensive Tests')

        toggle_res = self.client.post(
            reverse('tasks:toggle', kwargs={'pk': new_task.pk}),
            follow=True,
        )
        self.assertEqual(toggle_res.status_code, 200)
        new_task.refresh_from_db()
        self.assertTrue(new_task.is_completed)

        delete_res = self.client.post(
            reverse('tasks:delete', kwargs={'pk': new_task.pk}),
            follow=True,
        )
        self.assertEqual(delete_res.status_code, 200)
        self.assertFalse(Task.objects.filter(pk=new_task.pk).exists())

    def test_category_list_create(self):
        res = self.client.post(
            reverse('tasks:categories'),
            {'name': 'Work', 'color': '#dc2626'},
            follow=True,
        )
        self.assertEqual(res.status_code, 200)
        self.assertTrue(Category.objects.filter(name='Work').exists())
