from django.urls import path
from . import views

urlpatterns = [
    path('', views.agent_list, name='agent_list'),
    path('create/', views.agent_create, name='agent_create'),
    path('<int:pk>/', views.agent_detail, name='agent_detail'),
    path('<int:pk>/edit/', views.agent_edit, name='agent_edit'),
    path('<int:pk>/delete/', views.agent_delete, name='agent_delete'),
    path('<int:agent_pk>/select-resumes/', views.select_resumes, name='select_resumes'),

    # Sesiones de evaluacion
    path('sessions/', views.session_list, name='session_list'),
    path('sessions/<int:session_pk>/run/', views.run_evaluation, name='run_evaluation'),
    path('sessions/<int:session_pk>/complete/', views.complete_session, name='complete_session'),
    path('sessions/<int:session_pk>/results/', views.evaluation_results, name='evaluation_results'),

    # API
    path('sessions/<int:session_pk>/evaluate/<int:resume_pk>/', views.evaluate_resume_api, name='evaluate_resume_api'),
]
