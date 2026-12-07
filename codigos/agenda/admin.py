from django.contrib import admin

from .models import Atendimento, Pet, Responsavel

admin.site.register([Responsavel, Pet, Atendimento])
