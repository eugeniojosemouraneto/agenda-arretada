from django import forms


class EditarPerfilForm(forms.Form):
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
    email = forms.EmailField(
        label='E-mail',
        widget=forms.EmailInput(
            attrs={
                'placeholder': 'seu-email@exemplo.com',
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


class AlterarSenhaForm(forms.Form):
    senha_atual = forms.CharField(
        label='Senha atual',
        strip=False,
        widget=forms.PasswordInput(
            attrs={
                'placeholder': 'Digite sua senha atual',
            }
        ),
    )
    nova_senha = forms.CharField(
        label='Nova senha',
        strip=False,
        widget=forms.PasswordInput(
            attrs={
                'placeholder': 'Digite a nova senha',
            }
        ),
    )
    confirmar_nova_senha = forms.CharField(
        label='Confirmar nova senha',
        strip=False,
        widget=forms.PasswordInput(
            attrs={
                'placeholder': 'Repita a nova senha',
            }
        ),
    )

    def clean(self):
        cleaned_data = super().clean()
        nova_senha = cleaned_data.get('nova_senha')
        confirmar_nova_senha = cleaned_data.get('confirmar_nova_senha')

        if nova_senha and confirmar_nova_senha and nova_senha != confirmar_nova_senha:
            self.add_error('confirmar_nova_senha', 'A nova senha e a confirmação não coincidem.')

        return cleaned_data