from django.contrib.auth import views as auth_views
from django.urls import path

from . import views

urlpatterns = [
    path('login/', auth_views.LoginView.as_view(template_name='agenda/login.html'), name='login'),
    path('sair/', auth_views.LogoutView.as_view(), name='logout'),
    path('', views.home, name='home'),

    path('responsaveis/', views.responsavel_lista, name='responsavel_lista'),
    path('responsaveis/novo/', views.responsavel_form, name='responsavel_novo'),
    path('responsaveis/<int:pk>/editar/', views.responsavel_form, name='responsavel_editar'),
    path('responsaveis/<int:pk>/excluir/', views.responsavel_excluir, name='responsavel_excluir'),

    path('pets/', views.pet_lista, name='pet_lista'),
    path('pets/novo/', views.pet_form, name='pet_novo'),
    path('pets/<int:pk>/', views.pet_detalhe, name='pet_detalhe'),
    path('pets/<int:pk>/editar/', views.pet_form, name='pet_editar'),
    path('pets/<int:pk>/excluir/', views.pet_excluir, name='pet_excluir'),

    path('atendimentos/', views.atendimento_lista, name='atendimento_lista'),
    path('atendimentos/novo/', views.atendimento_form, name='atendimento_novo'),
    path('atendimentos/<int:pk>/editar/', views.atendimento_form, name='atendimento_editar'),
    path('atendimentos/<int:pk>/status/<str:novo>/', views.atendimento_status, name='atendimento_status'),
    path('atendimentos/<int:pk>/excluir/', views.atendimento_excluir, name='atendimento_excluir'),

    path('relatorios/', views.relatorio, name='relatorio'),
]
