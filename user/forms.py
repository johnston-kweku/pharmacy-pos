from django import forms
from .models import User
from django.contrib.auth.forms import AuthenticationForm

class UserCreationForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput)
    

    class Meta:
        model = User
        fields = ['username', 'password', 'role']

    def __init__(self,*args, **kwargs):
        creator = kwargs.pop('creator')
        super().__init__(*args, **kwargs)

        allowed_roles = [
            role for role, label in User.Role.choices
            if creator.can_create_role(role)
        ]

        self.fields['role'].choices = [
            (role, label) for role, label in User.Role.choices
            if role in allowed_roles
        ]

class RoleLoginForm(AuthenticationForm):
    role = forms.ChoiceField(choices=User.Role.choices, required=True)


