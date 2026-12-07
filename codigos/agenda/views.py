from collections import Counter
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import ProtectedError, Q
from django.utils import timezone
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import (AtendimentoForm, FiltroAtendimentoForm, FiltroRelatorioForm,
                    PetForm, ResponsavelForm)
from .models import Atendimento, Pet, Responsavel


def filtrar_atendimentos(form):
    """Aplica os filtros já validados do formulário em uma busca de atendimentos."""
    dados = form.cleaned_data
    atendimentos = Atendimento.objects.select_related('pet', 'pet__responsavel')
    if dados.get('pet'):
        atendimentos = atendimentos.filter(pet=dados['pet'])
    if dados.get('tipo'):
        atendimentos = atendimentos.filter(tipo=dados['tipo'])
    if dados.get('status'):
        atendimentos = atendimentos.filter(status=dados['status'])
    if dados.get('inicio'):
        atendimentos = atendimentos.filter(data__gte=dados['inicio'])
    if dados.get('fim'):
        atendimentos = atendimentos.filter(data__lte=dados['fim'])
    return atendimentos


def excluir_objeto(request, objeto, voltar, mensagem_bloqueio):
    """Tela de confirmação + exclusão. Se houver vínculos (PROTECT), bloqueia."""
    if request.method == 'POST':
        try:
            objeto.delete()
            messages.success(request, 'Registro excluído com sucesso.')
        except ProtectedError:
            messages.error(request, mensagem_bloqueio)
        return redirect(voltar)
    return render(request, 'agenda/confirmar_exclusao.html', {'objeto': objeto, 'voltar': voltar})


@login_required
def home(request):
    proximos = Atendimento.objects.filter(
        status='Agendado', data__gte=timezone.localdate()).select_related('pet').order_by('data', 'horario')[:5]
    return render(request, 'agenda/home.html', {
        'total_pets': Pet.objects.count(),
        'total_responsaveis': Responsavel.objects.count(),
        'total_atendimentos': Atendimento.objects.count(),
        'total_agendados': Atendimento.objects.filter(status='Agendado').count(),
        'proximos': proximos,
    })


# ---------- Responsáveis ----------

@login_required
def responsavel_lista(request):
    busca = request.GET.get('q', '').strip()
    responsaveis = Responsavel.objects.all()
    if busca:
        responsaveis = responsaveis.filter(Q(nome__icontains=busca) | Q(telefone__icontains=busca))
    return render(request, 'agenda/responsavel_lista.html', {'responsaveis': responsaveis, 'busca': busca})


@login_required
def responsavel_form(request, pk=None):
    responsavel = get_object_or_404(Responsavel, pk=pk) if pk else None
    form = ResponsavelForm(request.POST or None, instance=responsavel)
    if form.is_valid():
        form.save()
        messages.success(request, 'Responsável salvo com sucesso.')
        return redirect('responsavel_lista')
    return render(request, 'agenda/form.html', {
        'form': form, 'titulo': 'Editar responsável' if pk else 'Novo responsável',
        'voltar': 'responsavel_lista'})


@login_required
def responsavel_excluir(request, pk):
    responsavel = get_object_or_404(Responsavel, pk=pk)
    return excluir_objeto(request, responsavel, 'responsavel_lista',
                          'Não é possível excluir: este responsável possui pets cadastrados.')


# ---------- Pets ----------

@login_required
def pet_lista(request):
    busca = request.GET.get('q', '').strip()
    especie = request.GET.get('especie', '')
    pets = Pet.objects.select_related('responsavel')
    if busca:
        pets = pets.filter(Q(nome__icontains=busca) | Q(raca__icontains=busca)
                           | Q(responsavel__nome__icontains=busca))
    if especie:
        pets = pets.filter(especie=especie)
    return render(request, 'agenda/pet_lista.html', {
        'pets': pets, 'busca': busca, 'especie': especie, 'especies': Pet.ESPECIES})


@login_required
def pet_form(request, pk=None):
    pet = get_object_or_404(Pet, pk=pk) if pk else None
    form = PetForm(request.POST or None, instance=pet)
    if form.is_valid():
        form.save()
        messages.success(request, 'Pet salvo com sucesso.')
        return redirect('pet_lista')
    return render(request, 'agenda/form.html', {
        'form': form, 'titulo': 'Editar pet' if pk else 'Novo pet',
        'voltar': 'pet_lista', 'e_pet': True})


@login_required
def pet_detalhe(request, pk):
    pet = get_object_or_404(Pet.objects.select_related('responsavel'), pk=pk)
    return render(request, 'agenda/pet_detalhe.html', {'pet': pet, 'atendimentos': pet.atendimentos.all()})


@login_required
def pet_excluir(request, pk):
    pet = get_object_or_404(Pet, pk=pk)
    return excluir_objeto(request, pet, 'pet_lista',
                          'Não é possível excluir: este pet possui atendimentos vinculados.')


# ---------- Atendimentos ----------

@login_required
def atendimento_lista(request):
    form = FiltroAtendimentoForm(request.GET or None)
    atendimentos = Atendimento.objects.select_related('pet')
    if form.is_valid():
        atendimentos = filtrar_atendimentos(form)
    return render(request, 'agenda/atendimento_lista.html', {'form': form, 'atendimentos': atendimentos})


@login_required
def atendimento_form(request, pk=None):
    atendimento = get_object_or_404(Atendimento, pk=pk) if pk else None
    inicial = {'pet': request.GET.get('pet')}  # vem do botão "Novo atendimento" do pet
    form = AtendimentoForm(request.POST or None, instance=atendimento, initial=inicial)
    if form.is_valid():
        form.save()
        messages.success(request, 'Atendimento salvo com sucesso.')
        return redirect('atendimento_lista')
    return render(request, 'agenda/form.html', {
        'form': form, 'titulo': 'Editar atendimento' if pk else 'Novo atendimento',
        'voltar': 'atendimento_lista'})


@login_required
@require_POST
def atendimento_status(request, pk, novo):
    atendimento = get_object_or_404(Atendimento, pk=pk)
    # Regra: só atendimentos "Agendado" podem ser concluídos ou cancelados
    novos = {'concluir': 'Concluído', 'cancelar': 'Cancelado'}
    if atendimento.status != 'Agendado' or novo not in novos:
        messages.error(request, 'Só é possível alterar o status de atendimentos agendados.')
    else:
        atendimento.status = novos[novo]
        atendimento.save()
        messages.success(request, f'Atendimento marcado como {novos[novo].lower()}.')
    return redirect('atendimento_lista')


@login_required
def atendimento_excluir(request, pk):
    atendimento = get_object_or_404(Atendimento, pk=pk)
    return excluir_objeto(request, atendimento, 'atendimento_lista', 'Não foi possível excluir.')


# ---------- Relatório ----------

@login_required
def relatorio(request):
    form = FiltroRelatorioForm(request.GET or None)
    dados = None
    # Sem filtros, gera o relatório geral (UC09 - fluxo 3a)
    if not request.GET or form.is_valid():
        atendimentos = filtrar_atendimentos(form) if request.GET else Atendimento.objects.all()
        por_status = Counter(atendimentos.values_list('status', flat=True))
        por_tipo = Counter(atendimentos.values_list('tipo', flat=True))
        dados = {
            'total': atendimentos.count(),
            'por_status': [(nome, por_status[nome]) for nome, _ in Atendimento.STATUS],
            'por_tipo': [(nome, por_tipo[nome]) for nome, _ in Atendimento.TIPOS],
            'cancelados': por_status['Cancelado'],
        }
    pets_por_especie = Counter(Pet.objects.values_list('especie', flat=True))
    return render(request, 'agenda/relatorio.html', {
        'form': form, 'dados': dados, 'pets_por_especie': dict(pets_por_especie).items(),
        'total_pets': Pet.objects.count()})
