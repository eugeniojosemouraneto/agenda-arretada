import re
from typing import Optional

from django import forms

PADRAO_COR_HEX = re.compile(r'^#[0-9A-Fa-f]{6}$')


class AreaForm(forms.Form):
    nome = forms.CharField(
        label='Nome da área',
        max_length=100,
        widget=forms.TextInput(
            attrs={
                'placeholder': 'Ex: Faculdade, Trabalho, Saúde',
                'autofocus': True,
            }
        ),
    )
    descricao = forms.CharField(
        label='Descrição',
        required=False,
        widget=forms.Textarea(
            attrs={
                'rows': 3,
                'placeholder': 'Contexto geral ou objetivo desta área (opcional)',
            }
        ),
    )
    cor = forms.CharField(
        label='Cor de identificação',
        max_length=7,
        required=False,
        widget=forms.TextInput(
            attrs={
                'type': 'color',
                'style': 'width: 4.5rem; height: 2.5rem; padding: 0.2rem; cursor: pointer;',
            }
        ),
    )

    def clean_nome(self) -> str:
        nome: str = (self.cleaned_data.get('nome') or '').strip()
        if not nome:
            raise forms.ValidationError('O nome da área é obrigatório.')
        return nome

    def clean_descricao(self) -> str:
        return (self.cleaned_data.get('descricao') or '').strip()

    def clean_cor(self) -> Optional[str]:
        cor: str = (self.cleaned_data.get('cor') or '').strip().upper()
        if not cor:
            return None
        if not PADRAO_COR_HEX.match(cor):
            raise forms.ValidationError('Informe um código hexadecimal válido (ex: #3B82F6).')
        return cor