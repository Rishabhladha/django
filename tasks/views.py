from django.contrib import messages
from django.db.models import Q
from django.http import HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views.decorators.http import require_POST
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from .forms import CategoryForm, TaskForm
from .models import Category, Task


class TaskListView(ListView):
    """Display tasks with search, category, and completion filters."""

    model = Task
    template_name = 'tasks/task_list.html'
    context_object_name = 'tasks'

    def get_queryset(self):
        queryset = super().get_queryset().select_related('category')
        query = self.request.GET.get('q', '').strip()
        category_id = self.request.GET.get('category', '').strip()
        status = self.request.GET.get('status', '').strip()

        if query:
            queryset = queryset.filter(
                Q(title__icontains=query) | Q(description__icontains=query)
            )
        if category_id.isdigit():
            queryset = queryset.filter(category_id=int(category_id))
        if status == 'pending':
            queryset = queryset.filter(is_completed=False)
        elif status == 'completed':
            queryset = queryset.filter(is_completed=True)

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        all_tasks = Task.objects.all()
        context['categories'] = Category.objects.all()
        context['total_count'] = all_tasks.count()
        context['completed_count'] = all_tasks.filter(is_completed=True).count()
        context['pending_count'] = all_tasks.filter(is_completed=False).count()
        context['current_query'] = self.request.GET.get('q', '')
        context['current_category'] = self.request.GET.get('category', '')
        context['current_status'] = self.request.GET.get('status', '')
        return context


class TaskDetailView(DetailView):
    """Show full details for a single task."""

    model = Task
    template_name = 'tasks/task_detail.html'
    context_object_name = 'task'


class TaskCreateView(CreateView):
    """Create a new task using TaskForm."""

    model = Task
    form_class = TaskForm
    template_name = 'tasks/task_form.html'
    success_url = reverse_lazy('tasks:list')

    def form_valid(self, form):
        messages.success(self.request, f'Task "{form.instance.title}" created.')
        return super().form_valid(form)


class TaskUpdateView(UpdateView):
    """Edit an existing task using TaskForm."""

    model = Task
    form_class = TaskForm
    template_name = 'tasks/task_form.html'

    def form_valid(self, form):
        messages.success(self.request, f'Task "{form.instance.title}" updated.')
        return super().form_valid(form)


class TaskDeleteView(DeleteView):
    """Confirm and delete an existing task."""

    model = Task
    template_name = 'tasks/task_confirm_delete.html'
    success_url = reverse_lazy('tasks:list')

    def form_valid(self, form):
        messages.info(self.request, f'Task "{self.object.title}" deleted.')
        return super().form_valid(form)


@require_POST
def toggle_task_status(request: HttpRequest, pk: int) -> HttpResponse:
    """Function-based view to toggle a task's completion status."""
    task = get_object_or_404(Task, pk=pk)
    task.is_completed = not task.is_completed
    task.save(update_fields=['is_completed', 'updated_at'])
    state = 'completed' if task.is_completed else 'marked as pending'
    messages.success(request, f'Task "{task.title}" {state}.')
    return redirect(request.POST.get('next') or 'tasks:list')


def category_list_create(request: HttpRequest) -> HttpResponse:
    """Function-based view to list categories and handle creation."""
    if request.method == 'POST':
        form = CategoryForm(request.POST)
        if form.is_valid():
            category = form.save()
            messages.success(request, f'Category "{category.name}" added.')
            return redirect('tasks:categories')
    else:
        form = CategoryForm()

    categories = Category.objects.all()
    return render(
        request,
        'tasks/category_list.html',
        {'form': form, 'categories': categories},
    )
