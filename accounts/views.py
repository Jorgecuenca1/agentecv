from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages


def home(request):
    """Pagina de inicio"""
    return render(request, 'home.html')


def register_view(request):
    """Vista de registro de usuarios"""
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Cuenta creada exitosamente!')
            return redirect('dashboard')
    else:
        form = UserCreationForm()

    return render(request, 'accounts/register.html', {'form': form})


def login_view(request):
    """Vista de login"""
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'Bienvenido {user.username}!')
            return redirect('dashboard')
    else:
        form = AuthenticationForm()

    return render(request, 'accounts/login.html', {'form': form})


def logout_view(request):
    """Vista de logout"""
    logout(request)
    messages.info(request, 'Has cerrado sesion correctamente.')
    return redirect('home')


@login_required
def dashboard(request):
    """Dashboard principal del usuario"""
    from agents.models import Agent, EvaluationSession
    from resumes.models import Resume

    user_agents = Agent.objects.filter(user=request.user)
    user_sessions = EvaluationSession.objects.filter(user=request.user)[:5]
    total_resumes = Resume.objects.filter(activo=True).count()

    context = {
        'agents': user_agents,
        'sessions': user_sessions,
        'total_resumes': total_resumes,
    }
    return render(request, 'accounts/dashboard.html', context)
