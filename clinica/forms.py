from django import forms
from django.core.exceptions import ValidationError

from .models import (
    Tutor, Animal, Agendamento, Atendimento, Vacina, Exame,
    MetodoPagamento, Servico, AtendimentoServico, Pagamento,
)


class BaseModelForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "form-control")


class TutorForm(BaseModelForm):
    class Meta:
        model = Tutor
        fields = ["nome_completo", "cpf", "telefone", "email", "endereco", "ativo"]


class AnimalForm(BaseModelForm):
    class Meta:
        model = Animal
        fields = ["tutor", "nome", "especie", "raca", "sexo", "data_nascimento", "idade_aproximada", "observacoes", "ativo"]
        widgets = {"data_nascimento": forms.DateInput(attrs={"type": "date"})}


class AgendamentoForm(BaseModelForm):
    class Meta:
        model = Agendamento
        fields = ["animal", "veterinario", "recepcionista", "data_hora_inicio", "data_hora_fim", "motivo", "status", "observacoes"]
        widgets = {
            "data_hora_inicio": forms.DateTimeInput(attrs={"type": "datetime-local"}),
            "data_hora_fim": forms.DateTimeInput(attrs={"type": "datetime-local"}),
        }

    def clean(self):
        cleaned = super().clean()
        inicio = cleaned.get("data_hora_inicio")
        fim = cleaned.get("data_hora_fim")
        veterinario = cleaned.get("veterinario")
        if inicio and fim and fim <= inicio:
            raise ValidationError("O término deve ser posterior ao início.")
        if inicio and fim and veterinario:
            conflitos = Agendamento.objects.filter(
                veterinario=veterinario,
                status__in=["Agendado", "Confirmado"],
                data_hora_inicio__lt=fim,
                data_hora_fim__gt=inicio,
            )
            if self.instance.pk:
                conflitos = conflitos.exclude(pk=self.instance.pk)
            if conflitos.exists():
                raise ValidationError("O veterinário já possui um agendamento nesse horário.")
        return cleaned


class AtendimentoForm(BaseModelForm):
    class Meta:
        model = Atendimento
        fields = ["agendamento", "animal", "veterinario", "diagnostico", "tratamento", "prescricao", "valor_total", "status_financeiro"]


class VacinaForm(BaseModelForm):
    class Meta:
        model = Vacina
        fields = ["animal", "atendimento", "tipo_vacina", "data_aplicacao", "data_proxima_dose", "lote"]
        widgets = {"data_aplicacao": forms.DateInput(attrs={"type": "date"}), "data_proxima_dose": forms.DateInput(attrs={"type": "date"})}


class ExameForm(BaseModelForm):
    class Meta:
        model = Exame
        fields = ["animal", "atendimento", "tipo_exame", "data_solicitacao", "data_resultado", "resultado", "status"]
        widgets = {"data_solicitacao": forms.DateInput(attrs={"type": "date"}), "data_resultado": forms.DateInput(attrs={"type": "date"})}


class MetodoPagamentoForm(BaseModelForm):
    class Meta:
        model = MetodoPagamento
        fields = ["nome", "permite_parcelamento", "max_parcelas", "ativo"]


class ServicoForm(BaseModelForm):
    class Meta:
        model = Servico
        fields = ["nome", "descricao", "categoria", "valor", "duracao_minutos", "ativo"]


class AtendimentoServicoForm(BaseModelForm):
    class Meta:
        model = AtendimentoServico
        fields = ["atendimento", "servico", "quantidade", "valor_unitario", "desconto"]

    def clean(self):
        cleaned = super().clean()
        servico = cleaned.get("servico")
        if servico and not servico.ativo:
            raise ValidationError("Não é permitido vincular serviços inativos.")
        return cleaned


class PagamentoForm(BaseModelForm):
    class Meta:
        model = Pagamento
        fields = ["atendimento", "tutor", "metodo_pagamento", "usuario_registro", "valor", "quantidade_parcelas", "status", "codigo_comprovante", "justificativa_estorno"]
