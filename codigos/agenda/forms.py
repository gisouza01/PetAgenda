from django import forms

from .models import Atendimento, Pet, Responsavel

DATA = forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d')
HORA = forms.TimeInput(attrs={'type': 'time'}, format='%H:%M')


class ResponsavelForm(forms.ModelForm):
    class Meta:
        model = Responsavel
        fields = ['nome', 'telefone', 'email']


class PetForm(forms.ModelForm):
    class Meta:
        model = Pet
        fields = ['nome', 'especie', 'raca', 'sexo', 'data_nascimento', 'responsavel', 'observacoes']
        widgets = {
            'data_nascimento': DATA,
            'observacoes': forms.Textarea(attrs={'rows': 3}),
            'raca': forms.TextInput(attrs={'list': 'lista-racas', 'autocomplete': 'off'}),
        }


class AtendimentoForm(forms.ModelForm):
    class Meta:
        model = Atendimento
        fields = ['pet', 'tipo', 'data', 'horario', 'descricao', 'observacoes']
        widgets = {
            'data': DATA,
            'horario': HORA,
            'observacoes': forms.Textarea(attrs={'rows': 3}),
        }


class FiltroAtendimentoForm(forms.Form):
    """Filtros usados na lista de atendimentos e no relatório."""
    pet = forms.ModelChoiceField(Pet.objects.all(), required=False, empty_label='Todos')
    tipo = forms.ChoiceField(choices=[('', 'Todos')] + Atendimento.TIPOS, required=False)
    status = forms.ChoiceField(choices=[('', 'Todos')] + Atendimento.STATUS, required=False)
    inicio = forms.DateField(label='De', required=False, widget=DATA)
    fim = forms.DateField(label='Até', required=False, widget=DATA)

    def clean(self):
        dados = super().clean()
        if dados.get('inicio') and dados.get('fim') and dados['inicio'] > dados['fim']:
            raise forms.ValidationError('A data inicial não pode ser maior que a data final.')
        return dados


class FiltroRelatorioForm(FiltroAtendimentoForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        del self.fields['pet']  # o relatório não filtra por pet
