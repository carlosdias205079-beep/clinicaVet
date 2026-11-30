from django.contrib import admin

from .models import (
    Usuario, Tutor, Animal, Agendamento, Atendimento, Vacina, Exame,
    MetodoPagamento, Pagamento, Servico, AtendimentoServico,
)


@admin.register(Usuario)
class UsuarioAdmin(admin.ModelAdmin):
    list_display = ("nome_completo", "perfil", "registro_profissional", "ativo")
    list_filter = ("perfil", "ativo")
    search_fields = ("nome_completo", "registro_profissional")


@admin.register(Tutor)
class TutorAdmin(admin.ModelAdmin):
    list_display = ("nome_completo", "cpf", "telefone", "ativo")
    list_filter = ("ativo",)
    search_fields = ("nome_completo", "cpf", "email")


@admin.register(Animal)
class AnimalAdmin(admin.ModelAdmin):
    list_display = ("nome", "especie", "raca", "tutor", "ativo")
    list_filter = ("especie", "ativo")
    search_fields = ("nome", "tutor__nome_completo")


@admin.register(Agendamento)
class AgendamentoAdmin(admin.ModelAdmin):
    list_display = ("animal", "veterinario", "data_hora_inicio", "status")
    list_filter = ("status",)


@admin.register(Atendimento)
class AtendimentoAdmin(admin.ModelAdmin):
    list_display = ("animal", "veterinario", "data_atendimento", "status_financeiro")
    list_filter = ("status_financeiro",)


admin.site.register(Vacina)
admin.site.register(Exame)
admin.site.register(MetodoPagamento)
admin.site.register(Pagamento)
admin.site.register(Servico)
admin.site.register(AtendimentoServico)
