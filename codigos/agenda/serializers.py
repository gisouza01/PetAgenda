from django.core.exceptions import ValidationError as ErroDjango
from rest_framework import serializers

from .models import Atendimento, Pet, Responsavel


class ValidaRegrasMixin:
    """Faz a API usar as mesmas regras do models.py (o clean() de cada model)."""

    def validate(self, dados):
        modelo = self.Meta.model
        objeto = modelo()
        if self.instance:  # edição: começa com os valores atuais
            for campo in self.Meta.fields:
                if hasattr(self.instance, campo):
                    setattr(objeto, campo, getattr(self.instance, campo))
            objeto.pk = self.instance.pk
        for campo, valor in dados.items():
            setattr(objeto, campo, valor)
        try:
            objeto.clean()
        except ErroDjango as erro:
            raise serializers.ValidationError(erro.message_dict if hasattr(erro, 'error_dict') else erro.messages)
        return dados


class ResponsavelSerializer(serializers.ModelSerializer):
    class Meta:
        model = Responsavel
        fields = ['id', 'nome', 'telefone', 'email']


class PetSerializer(ValidaRegrasMixin, serializers.ModelSerializer):
    responsavel_nome = serializers.CharField(source='responsavel.nome', read_only=True)

    class Meta:
        model = Pet
        fields = ['id', 'nome', 'especie', 'raca', 'sexo', 'data_nascimento',
                  'observacoes', 'responsavel', 'responsavel_nome']


class AtendimentoSerializer(ValidaRegrasMixin, serializers.ModelSerializer):
    pet_nome = serializers.CharField(source='pet.nome', read_only=True)

    class Meta:
        model = Atendimento
        fields = ['id', 'pet', 'pet_nome', 'tipo', 'data', 'horario', 'descricao', 'observacoes', 'status']
        read_only_fields = ['status']  # o status muda só pelas ações /concluir/ e /cancelar/
