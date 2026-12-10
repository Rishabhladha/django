# django

A working **TaskFlow** web application built with Django to demonstrate core Django concepts cleanly.

## Django Concepts Demonstrated

- **Project & App Architecture**: `mysite` project configuration paired with the modular `tasks` app.
- **Models & ORM**: `Category` and `Task` models with `ForeignKey`, `TextChoices`, timestamps, `Meta` ordering, `get_absolute_url()`, and `Q` object search filtering.
- **Migrations**: Schema tracked under `tasks/migrations/`.
- **Views (CBVs & FBVs)**:
  - Class-Based Views: `ListView`, `DetailView`, `CreateView`, `UpdateView`, `DeleteView`.
  - Function-Based Views: `toggle_task_status` (`@require_POST`, `get_object_or_404`) and `category_list_create`.
- **Forms & Validation**: `ModelForm` classes (`TaskForm`, `CategoryForm`) with custom `clean_*` validation and HTML widgets.
- **Templates & Static Files**: Template inheritance (`base.html`), `{% url %}`, `{% csrf_token %}`, flash `messages`, and CSS under `tasks/static/tasks/css/style.css`.
- **Django Admin**: Customized `ModelAdmin` classes with `list_display`, `list_filter`, `search_fields`, and `list_editable`.
- **Automated Tests**: Model, form, and view tests in `tasks/tests.py`.

## Quick Start (Windows PowerShell)

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Then open http://127.0.0.1:8000/ in your browser.

To access the Django Admin panel at http://127.0.0.1:8000/admin/, create a superuser first:

```powershell
python manage.py createsuperuser
```

## Run Tests

```powershell
python manage.py test
```
