from django import forms
from django.contrib.auth.forms import AuthenticationForm


class LoginForm(AuthenticationForm):
    username = forms.CharField(
        label='Usuário',
        max_length=150,
        widget=forms.TextInput(
            attrs={
                'placeholder': 'Seu nome de usuário',
                'autofocus': True,
            }
        ),
    )
    password = forms.CharField(
        label='Senha',
        strip=False,
        widget=forms.PasswordInput(
            attrs={
                'placeholder': 'Sua senha',
            }
        ),
    )


class CadastroUsuarioForm(forms.Form):
    username = forms.CharField(
        label='Nome de usuário',
        max_length=150,
        widget=forms.TextInput(
            attrs={
                'placeholder': 'Ex: eugenio',
            }
        ),
    )
    email = forms.EmailField(
        label='E-mail',
        widget=forms.EmailInput(
            attrs={
                'placeholder': 'seu-email@exemplo.com',
            }
        ),
    )
    first_name = forms.CharField(
        label='Nome',
        max_length=150,
        required=False,
        widget=forms.TextInput(
            attrs={
                'placeholder': 'Primeiro nome',
            }
        ),
    )
    last_name = forms.CharField(
        label='Sobrenome',
        max_length=150,
        required=False,
        widget=forms.TextInput(
            attrs={
                'placeholder': 'Sobrenome',
            }
        ),
    )
    telefone = forms.CharField(
        label='Telefone (com DDD)',
        max_length=20,
        required=False,
        widget=forms.TextInput(
            attrs={
                'placeholder': 'Ex: 62999998888',
            }
        ),
    )
    password = forms.CharField(
        label='Senha',
        strip=False,
        widget=forms.PasswordInput(
            attrs={
                'placeholder': 'Crie uma senha',
            }
        ),
    )
    confirmar_password = forms.CharField(
        label='Confirmar senha',
        strip=False,
        widget=forms.PasswordInput(
            attrs={
                'placeholder': 'Repita a senha',
            }
        ),
    )

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        confirmar_password = cleaned_data.get('confirmar_password')

        if password and confirmar_password and password != confirmar_password:
            self.add_error('confirmar_password', 'As senhas informadas não coincidem.')

        return cleaned_data