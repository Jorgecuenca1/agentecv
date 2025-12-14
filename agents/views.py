from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.utils import timezone
from .models import Agent, Evaluation, EvaluationSession
from .forms import AgentForm
from .ai_service import CVAnalyzerService
from resumes.models import Resume


@login_required
def agent_list(request):
    """Lista de agentes del usuario"""
    agents = Agent.objects.filter(user=request.user)
    return render(request, 'agents/agent_list.html', {'agents': agents})


@login_required
def agent_create(request):
    """Crear un nuevo agente"""
    if request.method == 'POST':
        form = AgentForm(request.POST)
        if form.is_valid():
            agent = form.save(commit=False)
            agent.user = request.user
            agent.save()
            messages.success(request, f'Agente "{agent.nombre}" creado exitosamente!')
            return redirect('agent_detail', pk=agent.pk)
    else:
        form = AgentForm()

    return render(request, 'agents/agent_form.html', {'form': form, 'title': 'Crear Agente'})


@login_required
def agent_detail(request, pk):
    """Detalle de un agente"""
    agent = get_object_or_404(Agent, pk=pk, user=request.user)
    evaluations = Evaluation.objects.filter(agent=agent).order_by('-puntuacion')[:10]
    return render(request, 'agents/agent_detail.html', {
        'agent': agent,
        'evaluations': evaluations,
    })


@login_required
def agent_edit(request, pk):
    """Editar un agente"""
    agent = get_object_or_404(Agent, pk=pk, user=request.user)

    if request.method == 'POST':
        form = AgentForm(request.POST, instance=agent)
        if form.is_valid():
            form.save()
            messages.success(request, f'Agente "{agent.nombre}" actualizado!')
            return redirect('agent_detail', pk=agent.pk)
    else:
        form = AgentForm(instance=agent)

    return render(request, 'agents/agent_form.html', {
        'form': form,
        'agent': agent,
        'title': 'Editar Agente'
    })


@login_required
def agent_delete(request, pk):
    """Eliminar un agente"""
    agent = get_object_or_404(Agent, pk=pk, user=request.user)

    if request.method == 'POST':
        nombre = agent.nombre
        agent.delete()
        messages.success(request, f'Agente "{nombre}" eliminado.')
        return redirect('agent_list')

    return render(request, 'agents/agent_confirm_delete.html', {'agent': agent})


@login_required
def select_resumes(request, agent_pk):
    """Seleccionar hojas de vida para evaluar"""
    agent = get_object_or_404(Agent, pk=agent_pk, user=request.user)
    resumes = Resume.objects.filter(activo=True)

    if request.method == 'POST':
        selected_ids = request.POST.getlist('resumes')
        if not selected_ids:
            messages.error(request, 'Debes seleccionar al menos una hoja de vida.')
            return redirect('select_resumes', agent_pk=agent.pk)

        # Crear sesion de evaluacion
        session = EvaluationSession.objects.create(
            user=request.user,
            agent=agent,
            nombre_sesion=f"Evaluacion {agent.puesto_vacante} - {timezone.now().strftime('%Y-%m-%d %H:%M')}"
        )
        session.resumes.set(selected_ids)

        return redirect('run_evaluation', session_pk=session.pk)

    return render(request, 'agents/select_resumes.html', {
        'agent': agent,
        'resumes': resumes,
    })


@login_required
def run_evaluation(request, session_pk):
    """Ejecutar evaluacion de CVs"""
    session = get_object_or_404(EvaluationSession, pk=session_pk, user=request.user)

    if session.completada:
        return redirect('evaluation_results', session_pk=session.pk)

    context = {
        'session': session,
        'agent': session.agent,
        'resumes': session.resumes.all(),
    }
    return render(request, 'agents/run_evaluation.html', context)


@login_required
def evaluate_resume_api(request, session_pk, resume_pk):
    """API para evaluar una hoja de vida (llamada via AJAX)"""
    session = get_object_or_404(EvaluationSession, pk=session_pk, user=request.user)
    resume = get_object_or_404(Resume, pk=resume_pk)
    agent = session.agent

    # Verificar si ya existe evaluacion
    existing = Evaluation.objects.filter(agent=agent, resume=resume).first()
    if existing:
        return JsonResponse({
            'success': True,
            'already_evaluated': True,
            'data': {
                'puntuacion': existing.puntuacion,
                'recomendacion': existing.recomendacion,
                'fortalezas': existing.fortalezas,
                'debilidades': existing.debilidades,
                'justificacion': existing.justificacion,
            }
        })

    # Ejecutar analisis con IA
    analyzer = CVAnalyzerService()
    context_resumes = None
    if agent.usar_rag:
        context_resumes = list(session.resumes.exclude(pk=resume_pk)[:5])

    result = analyzer.analyze_resume(agent, resume, agent.usar_rag, context_resumes)

    if result['success']:
        data = result['data']
        evaluation = Evaluation.objects.create(
            agent=agent,
            resume=resume,
            user=request.user,
            puntuacion=data.get('puntuacion', 0),
            puntuacion_experiencia=data.get('puntuacion_experiencia', 0),
            puntuacion_educacion=data.get('puntuacion_educacion', 0),
            puntuacion_habilidades=data.get('puntuacion_habilidades', 0),
            puntuacion_otros=data.get('puntuacion_otros', 0),
            fortalezas=data.get('fortalezas', ''),
            debilidades=data.get('debilidades', ''),
            recomendacion=data.get('recomendacion', 'con_reservas'),
            justificacion=data.get('justificacion', ''),
        )
        return JsonResponse({'success': True, 'data': data})
    else:
        return JsonResponse({'success': False, 'error': result['error']})


@login_required
def complete_session(request, session_pk):
    """Marcar sesion como completada"""
    session = get_object_or_404(EvaluationSession, pk=session_pk, user=request.user)
    session.completada = True
    session.fecha_fin = timezone.now()
    session.save()
    return redirect('evaluation_results', session_pk=session.pk)


@login_required
def evaluation_results(request, session_pk):
    """Ver resultados de una sesion de evaluacion"""
    session = get_object_or_404(EvaluationSession, pk=session_pk, user=request.user)
    evaluations = Evaluation.objects.filter(
        agent=session.agent,
        resume__in=session.resumes.all()
    ).order_by('-puntuacion')

    return render(request, 'agents/evaluation_results.html', {
        'session': session,
        'evaluations': evaluations,
    })


@login_required
def session_list(request):
    """Lista de sesiones del usuario"""
    sessions = EvaluationSession.objects.filter(user=request.user)
    return render(request, 'agents/session_list.html', {'sessions': sessions})
