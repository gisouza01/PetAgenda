from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone


class Responsavel(models.Model):
    nome = models.CharField(max_length=100)
    telefone = models.CharField(max_length=20)
    email = models.EmailField(blank=True)

    class Meta:
        ordering = ['nome']
        verbose_name_plural = 'responsáveis'

    def __str__(self):
        return self.nome


class Pet(models.Model):
    ESPECIES = [('Cachorro', 'Cachorro'), ('Gato', 'Gato'), ('Outro', 'Outro')]
    SEXOS = [('M', 'Macho'), ('F', 'Fêmea')]

    nome = models.CharField(max_length=50)
    especie = models.CharField(max_length=30, choices=ESPECIES)
    raca = models.CharField('raça', max_length=60, blank=True)
    sexo = models.CharField(max_length=1, choices=SEXOS)
    data_nascimento = models.DateField('data de nascimento', null=True, blank=True)
    observacoes = models.TextField('observações', blank=True)
    # PROTECT: não deixa apagar um responsável que ainda tem pets
    responsavel = models.ForeignKey(Responsavel, on_delete=models.PROTECT, related_name='pets')

    class Meta:
        ordering = ['nome']

    def __str__(self):
        return f'{self.nome} ({self.especie})'

    def clean(self):
        # Regra: a data de nascimento não pode estar no futuro
        if self.data_nascimento and self.data_nascimento > timezone.localdate():
            raise ValidationError({'data_nascimento': 'A data de nascimento não pode ser futura.'})


class Atendimento(models.Model):
    TIPOS = [
        ('Banho', 'Banho'),
        ('Tosa', 'Tosa'),
        ('Banho e Tosa', 'Banho e Tosa'),
        ('Corte de Unhas', 'Corte de Unhas'),
        ('Higienização', 'Higienização'),
    ]
    STATUS = [('Agendado', 'Agendado'), ('Concluído', 'Concluído'), ('Cancelado', 'Cancelado')]

    # PROTECT: não deixa apagar um pet que tem atendimentos (UC05)
    pet = models.ForeignKey(Pet, on_delete=models.PROTECT, related_name='atendimentos')
    tipo = models.CharField(max_length=30, choices=TIPOS)
    data = models.DateField()
    horario = models.TimeField('horário')
    descricao = models.CharField('descrição', max_length=200, blank=True)
    observacoes = models.TextField('observações', blank=True)
    status = models.CharField(max_length=20, choices=STATUS, default='Agendado')

    class Meta:
        ordering = ['-data', '-horario']

    def __str__(self):
        return f'{self.tipo} - {self.pet.nome} em {self.data:%d/%m/%Y}'

    def clean(self):
        # Regra: não pode haver dois atendimentos ativos na mesma data e horário
        if self.data and self.horario and self.status != 'Cancelado':
            conflito = Atendimento.objects.filter(data=self.data, horario=self.horario).exclude(
                status='Cancelado').exclude(pk=self.pk)
            if conflito.exists():
                raise ValidationError('Já existe um atendimento nesse dia e horário.')
