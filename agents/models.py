from django.db import models
from django.contrib.auth.models import User
from resumes.models import Resume


class Agent(models.Model):
    """Modelo para configurar agentes de analisis de CV"""

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='agents')
    nombre = models.CharField(max_length=100)
    descripcion = models.TextField(blank=True)

    # Configuracion del agente
    usar_rag = models.BooleanField(default=False, help_text="Usar RAG para mejorar el analisis")
    criterios_evaluacion = models.TextField(
        help_text="Describe los criterios y cualidades que buscas en un candidato"
    )
    puesto_vacante = models.CharField(max_length=200, help_text="Nombre del puesto a cubrir")
    requisitos_obligatorios = models.TextField(
        blank=True,
        help_text="Requisitos que el candidato DEBE cumplir"
    )
    requisitos_deseables = models.TextField(
        blank=True,
        help_text="Requisitos que seria ideal que el candidato tenga"
    )

    # Pesos de evaluacion
    peso_experiencia = models.IntegerField(default=30, help_text="Peso de experiencia (0-100)")
    peso_educacion = models.IntegerField(default=20, help_text="Peso de educacion (0-100)")
    peso_habilidades = models.IntegerField(default=30, help_text="Peso de habilidades (0-100)")
    peso_otros = models.IntegerField(default=20, help_text="Peso de otros criterios (0-100)")

    # Campos de control
    activo = models.BooleanField(default=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Agente"
        verbose_name_plural = "Agentes"
        ordering = ['-fecha_creacion']

    def __str__(self):
        return f"{self.nombre} - {self.puesto_vacante}"

    def get_system_prompt(self):
        return f"""
        Eres un experto en recursos humanos especializado en analisis de hojas de vida.
        Tu tarea es evaluar candidatos para el puesto de: {self.puesto_vacante}

        CRITERIOS DE EVALUACION:
        {self.criterios_evaluacion}

        REQUISITOS OBLIGATORIOS:
        {self.requisitos_obligatorios}

        REQUISITOS DESEABLES:
        {self.requisitos_deseables}

        PESOS DE EVALUACION:
        - Experiencia: {self.peso_experiencia}%
        - Educacion: {self.peso_educacion}%
        - Habilidades: {self.peso_habilidades}%
        - Otros criterios: {self.peso_otros}%

        Debes analizar cada hoja de vida y proporcionar:
        1. Una puntuacion del 0 al 100
        2. Un resumen de fortalezas del candidato
        3. Un resumen de debilidades o areas de mejora
        4. Una recomendacion clara (Recomendado, Con reservas, No recomendado)
        5. Justificacion detallada de tu evaluacion
        """


class Evaluation(models.Model):
    """Modelo para almacenar evaluaciones de CVs"""

    RECOMMENDATIONS = [
        ('recomendado', 'Recomendado'),
        ('con_reservas', 'Con Reservas'),
        ('no_recomendado', 'No Recomendado'),
    ]

    agent = models.ForeignKey(Agent, on_delete=models.CASCADE, related_name='evaluations')
    resume = models.ForeignKey(Resume, on_delete=models.CASCADE, related_name='evaluations')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='evaluations')

    puntuacion = models.IntegerField(default=0)
    fortalezas = models.TextField(blank=True)
    debilidades = models.TextField(blank=True)
    recomendacion = models.CharField(max_length=20, choices=RECOMMENDATIONS)
    justificacion = models.TextField(blank=True)

    # Puntuaciones detalladas
    puntuacion_experiencia = models.IntegerField(default=0)
    puntuacion_educacion = models.IntegerField(default=0)
    puntuacion_habilidades = models.IntegerField(default=0)
    puntuacion_otros = models.IntegerField(default=0)

    fecha_evaluacion = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Evaluacion"
        verbose_name_plural = "Evaluaciones"
        ordering = ['-puntuacion']
        unique_together = ['agent', 'resume']

    def __str__(self):
        return f"{self.resume.nombre_completo} - {self.puntuacion}/100"


class EvaluationSession(models.Model):
    """Sesion de evaluacion de multiples CVs"""

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sessions')
    agent = models.ForeignKey(Agent, on_delete=models.CASCADE, related_name='sessions')
    resumes = models.ManyToManyField(Resume, related_name='sessions')

    nombre_sesion = models.CharField(max_length=200)
    completada = models.BooleanField(default=False)
    fecha_inicio = models.DateTimeField(auto_now_add=True)
    fecha_fin = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = "Sesion de Evaluacion"
        verbose_name_plural = "Sesiones de Evaluacion"
        ordering = ['-fecha_inicio']

    def __str__(self):
        return f"{self.nombre_sesion} - {self.agent.puesto_vacante}"
