from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Resume


@login_required
def resume_list(request):
    """Lista de todas las hojas de vida disponibles"""
    resumes = Resume.objects.filter(activo=True)

    # Filtros
    nivel_educacion = request.GET.get('nivel_educacion')
    experiencia_min = request.GET.get('experiencia_min')
    ciudad = request.GET.get('ciudad')

    if nivel_educacion:
        resumes = resumes.filter(nivel_educacion=nivel_educacion)
    if experiencia_min:
        resumes = resumes.filter(anos_experiencia__gte=int(experiencia_min))
    if ciudad:
        resumes = resumes.filter(ciudad__icontains=ciudad)

    context = {
        'resumes': resumes,
        'education_levels': Resume.EDUCATION_LEVELS,
    }
    return render(request, 'resumes/resume_list.html', context)


@login_required
def resume_detail(request, pk):
    """Detalle de una hoja de vida"""
    resume = get_object_or_404(Resume, pk=pk, activo=True)
    return render(request, 'resumes/resume_detail.html', {'resume': resume})
