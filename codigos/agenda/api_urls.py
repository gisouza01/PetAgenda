from rest_framework.routers import DefaultRouter

from django.urls import path

from .api_views import AtendimentoViewSet, PetViewSet, ResponsavelViewSet, racas

# O router cria sozinho as rotas: lista, detalhe, criar, editar e excluir
router = DefaultRouter()
router.register('responsaveis', ResponsavelViewSet, basename='api-responsavel')
router.register('pets', PetViewSet, basename='api-pet')
router.register('atendimentos', AtendimentoViewSet, basename='api-atendimento')

urlpatterns = [path('racas/', racas, name='api-racas')] + router.urls
