from datetime import timedelta
from unittest.mock import patch

from django.contrib.auth.models import User
from django.core.cache import cache
from django.test import TestCase
from django.utils import timezone

from .models import Atendimento, Pet, Responsavel


class PetAgendaTests(TestCase):
    def setUp(self):
        cache.clear()
        User.objects.create_user('teste', password='123')
        self.client.login(username='teste', password='123')
        self.dono = Responsavel.objects.create(nome='Ana', telefone='6199999')
        self.pet = Pet.objects.create(nome='Rex', especie='Cachorro', sexo='M', responsavel=self.dono)
        self.amanha = timezone.localdate() + timedelta(days=1)

    def test_login_obrigatorio(self):
        self.client.logout()
        self.assertEqual(self.client.get('/pets/').status_code, 302)
        self.assertEqual(self.client.get('/api/pets/').status_code, 403)

    def test_horario_duplicado_bloqueado(self):
        dados = {'pet': self.pet.pk, 'tipo': 'Banho', 'data': self.amanha, 'horario': '10:00'}
        self.client.post('/atendimentos/novo/', dados)
        self.client.post('/atendimentos/novo/', dados)
        self.assertEqual(Atendimento.objects.count(), 1)

    def test_pet_com_atendimento_nao_exclui(self):
        Atendimento.objects.create(pet=self.pet, tipo='Banho', data=self.amanha, horario='09:00')
        self.client.post(f'/pets/{self.pet.pk}/excluir/')
        self.assertTrue(Pet.objects.filter(pk=self.pet.pk).exists())

    def test_api_cria_pet_e_valida_regra(self):
        ok = self.client.post('/api/pets/', {'nome': 'Mia', 'especie': 'Gato', 'sexo': 'F',
                                              'responsavel': self.dono.pk}, content_type='application/json')
        self.assertEqual(ok.status_code, 201)
        futuro = self.client.post('/api/pets/', {'nome': 'Z', 'especie': 'Gato', 'sexo': 'F',
                                                  'data_nascimento': str(self.amanha),
                                                  'responsavel': self.dono.pk}, content_type='application/json')
        self.assertEqual(futuro.status_code, 400)

    @patch('agenda.dogapi.urllib.request.urlopen', side_effect=OSError('sem internet'))
    def test_dog_api_fora_do_ar(self, _):
        resposta = self.client.get('/api/racas/')
        self.assertEqual(resposta.status_code, 200)
        self.assertFalse(resposta.json()['disponivel'])

    @patch('agenda.dogapi.urllib.request.urlopen')
    def test_dog_api_funcionando(self, falso):
        falso.return_value.__enter__.return_value.read.return_value = (
            b'{"message": {"beagle": [], "hound": ["afghan"]}, "status": "success"}')
        resposta = self.client.get('/api/racas/').json()
        self.assertTrue(resposta['disponivel'])
        self.assertEqual(resposta['racas'], ['Afghan Hound', 'Beagle'])
