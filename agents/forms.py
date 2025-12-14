from django import forms
from .models import Agent


class AgentForm(forms.ModelForm):
    """Formulario para crear/editar agentes"""

    class Meta:
        model = Agent
        fields = [
            'nombre', 'descripcion', 'puesto_vacante',
            'criterios_evaluacion', 'requisitos_obligatorios',
            'requisitos_deseables', 'usar_rag',
            'peso_experiencia', 'peso_educacion',
            'peso_habilidades', 'peso_otros'
        ]
        widgets = {
            'nombre': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nombre del agente'
            }),
            'descripcion': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 2,
                'placeholder': 'Descripcion del agente (opcional)'
            }),
            'puesto_vacante': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: Desarrollador Python Senior'
            }),
            'criterios_evaluacion': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Describe las cualidades y criterios que buscas en el candidato ideal...'
            }),
            'requisitos_obligatorios': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Requisitos que el candidato DEBE cumplir...'
            }),
            'requisitos_deseables': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Requisitos que seria ideal que tenga...'
            }),
            'usar_rag': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),
            'peso_experiencia': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 0, 'max': 100
            }),
            'peso_educacion': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 0, 'max': 100
            }),
            'peso_habilidades': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 0, 'max': 100
            }),
            'peso_otros': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 0, 'max': 100
            }),
        }

    def clean(self):
        cleaned_data = super().clean()
        pesos = [
            cleaned_data.get('peso_experiencia', 0),
            cleaned_data.get('peso_educacion', 0),
            cleaned_data.get('peso_habilidades', 0),
            cleaned_data.get('peso_otros', 0),
        ]
        if sum(pesos) != 100:
            raise forms.ValidationError(
                'Los pesos deben sumar exactamente 100%'
            )
        return cleaned_data
