from django.contrib import admin
from .models import Resume

@admin.register(Resume)
class ResumeAdmin(admin.ModelAdmin):
    list_display = ['nombre_completo', 'titulo_profesional', 'nivel_educacion', 'anos_experiencia', 'ciudad', 'activo']
    list_filter = ['nivel_educacion', 'ciudad', 'activo']
    search_fields = ['nombre_completo', 'titulo_profesional', 'habilidades']
    ordering = ['-fecha_creacion']
