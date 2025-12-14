from django.contrib import admin
from .models import Agent, Evaluation, EvaluationSession

@admin.register(Agent)
class AgentAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'puesto_vacante', 'user', 'usar_rag', 'activo', 'fecha_creacion']
    list_filter = ['usar_rag', 'activo']
    search_fields = ['nombre', 'puesto_vacante']

@admin.register(Evaluation)
class EvaluationAdmin(admin.ModelAdmin):
    list_display = ['resume', 'agent', 'puntuacion', 'recomendacion', 'fecha_evaluacion']
    list_filter = ['recomendacion', 'agent']

@admin.register(EvaluationSession)
class EvaluationSessionAdmin(admin.ModelAdmin):
    list_display = ['nombre_sesion', 'agent', 'user', 'completada', 'fecha_inicio']
    list_filter = ['completada']
