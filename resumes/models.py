from django.db import models
from django.contrib.auth.models import User


class Resume(models.Model):
    """Modelo para almacenar hojas de vida"""

    EDUCATION_LEVELS = [
        ('bachiller', 'Bachiller'),
        ('tecnico', 'Tecnico'),
        ('tecnologo', 'Tecnologo'),
        ('profesional', 'Profesional'),
        ('especialista', 'Especialista'),
        ('magister', 'Magister'),
        ('doctorado', 'Doctorado'),
    ]

    nombre_completo = models.CharField(max_length=200)
    email = models.EmailField()
    telefono = models.CharField(max_length=20)
    ciudad = models.CharField(max_length=100)

    titulo_profesional = models.CharField(max_length=200)
    nivel_educacion = models.CharField(max_length=20, choices=EDUCATION_LEVELS)
    anos_experiencia = models.PositiveIntegerField(default=0)

    habilidades = models.TextField(help_text="Lista de habilidades separadas por coma")
    experiencia_laboral = models.TextField(help_text="Descripcion de experiencia laboral")
    formacion_academica = models.TextField(help_text="Detalle de formacion academica")

    idiomas = models.CharField(max_length=200, blank=True)
    certificaciones = models.TextField(blank=True)
    pretension_salarial = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    disponibilidad = models.CharField(max_length=100, default="Inmediata")

    perfil_profesional = models.TextField(help_text="Resumen del perfil profesional")

    activo = models.BooleanField(default=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)

    embedding = models.TextField(blank=True, null=True)

    class Meta:
        verbose_name = "Hoja de Vida"
        verbose_name_plural = "Hojas de Vida"
        ordering = ['-fecha_creacion']

    def __str__(self):
        return f"{self.nombre_completo} - {self.titulo_profesional}"

    def get_full_text(self):
        return f"""
        Nombre: {self.nombre_completo}
        Titulo: {self.titulo_profesional}
        Nivel Educacion: {self.get_nivel_educacion_display()}
        Anos de Experiencia: {self.anos_experiencia}
        Ciudad: {self.ciudad}

        PERFIL PROFESIONAL:
        {self.perfil_profesional}

        HABILIDADES:
        {self.habilidades}

        EXPERIENCIA LABORAL:
        {self.experiencia_laboral}

        FORMACION ACADEMICA:
        {self.formacion_academica}

        IDIOMAS: {self.idiomas}

        CERTIFICACIONES:
        {self.certificaciones}

        Pretension Salarial: {self.pretension_salarial}
        Disponibilidad: {self.disponibilidad}
        """
