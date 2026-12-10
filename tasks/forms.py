from django import forms

from .models import Category, Task


class CategoryForm(forms.ModelForm):
    """ModelForm for creating task categories."""

    class Meta:
        model = Category
        fields = ['name', 'color']
        widgets = {
            'name': forms.TextInput(attrs={'placeholder': 'e.g., Study, Work, Personal'}),
            'color': forms.TextInput(attrs={'type': 'color'}),
        }

    def clean_name(self) -> str:
        name = self.cleaned_data['name'].strip()
        if len(name) < 2:
            raise forms.ValidationError('Category name must be at least 2 characters long.')
        return name


class TaskForm(forms.ModelForm):
    """ModelForm for creating and updating tasks."""

    class Meta:
        model = Task
        fields = ['title', 'description', 'category', 'priority', 'due_date', 'is_completed']
        widgets = {
            'title': forms.TextInput(attrs={'placeholder': 'What needs to get done?'}),
            'description': forms.Textarea(
                attrs={'rows': 4, 'placeholder': 'Optional details, links, or notes...'}
            ),
            'due_date': forms.DateInput(attrs={'type': 'date'}),
        }

    def clean_title(self) -> str:
        title = self.cleaned_data['title'].strip()
        if len(title) < 3:
            raise forms.ValidationError('Task title must be at least 3 characters long.')
        return title
