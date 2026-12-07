from django.db.models import ProtectedError, Q
from rest_framework import status, viewsets
from rest_framework.decorators import action, api_view
from rest_framework.response import Response

from .dogapi import listar_racas
from .models import Atendimento, Pet, Responsavel
from .serializers import AtendimentoSerializer, PetSerializer, ResponsavelSerializer


class ExclusaoSegura:
    """Se o registro tem vínculos (PROTECT), devolve erro 409 em vez de quebrar."""

    def destroy(self, request, *args, **kwargs):
        try:
            return super().destroy(request, *args, **kwargs)
        except ProtectedError:
            return Response({'erro': 'Não é possível excluir: existem registros vinculados.'},
                            status=status.HTTP_409_CONFLICT)


class ResponsavelViewSet(ExclusaoSegura, viewsets.ModelViewSet):
    queryset = Responsavel.objects.all()
    serializer_class = ResponsavelSerializer


class PetViewSet(ExclusaoSegura, viewsets.ModelViewSet):
    serializer_class = PetSerializer

    def get_queryset(self):
        pets = Pet.objects.select_related('responsavel')
        busca = self.request.query_params.get('q')        # /api/pets/?q=rex
        especie = self.request.query_params.get('especie')  # /api/pets/?especie=Gato
        if busca:
            pets = pets.filter(Q(nome__icontains=busca) | Q(raca__icontains=busca))
        if especie:
            pets = pets.filter(especie=especie)
        return pets


class AtendimentoViewSet(ExclusaoSegura, viewsets.ModelViewSet):
    serializer_class = AtendimentoSerializer

    def get_queryset(self):
        atendimentos = Atendimento.objects.select_related('pet')
        for filtro in ('pet', 'status', 'tipo'):  # /api/atendimentos/?status=Agendado
            valor = self.request.query_params.get(filtro)
            if valor:
                atendimentos = atendimentos.filter(**{filtro: valor})
        return atendimentos

    def mudar_status(self, novo):
        atendimento = self.get_object()
        # Mesma regra do site: só "Agendado" pode ser concluído ou cancelado
        if atendimento.status != 'Agendado':
            return Response({'erro': 'Só atendimentos agendados podem mudar de status.'},
                            status=status.HTTP_400_BAD_REQUEST)
        atendimento.status = novo
        atendimento.save()
        return Response(self.get_serializer(atendimento).data)

    @action(detail=True, methods=['post'])
    def concluir(self, request, pk=None):
        return self.mudar_status('Concluído')

    @action(detail=True, methods=['post'])
    def cancelar(self, request, pk=None):
        return self.mudar_status('Cancelado')


@api_view(['GET'])
def racas(request):
    """GET /api/racas/ -> busca as raças na Dog CEO API (serviço externo)."""
    lista, erro = listar_racas()
    if erro:  # API externa fora do ar: avisa, mas não é um erro do nosso sistema
        return Response({'disponivel': False, 'racas': []})
    return Response({'disponivel': True, 'racas': lista})
