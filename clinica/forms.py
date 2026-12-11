from datetime import timedelta

from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth.forms import UserCreationForm
from django.core.exceptions import ValidationError
from django.db.models import Q
from django.utils import timezone

from .models import (
    Usuario, Tutor, Animal, Agendamento, Atendimento, Vacina, Exame,
    MetodoPagamento, Servico, AtendimentoServico, Pagamento,
)


class CadastroTutorForm(UserCreationForm):
    username = forms.CharField(required=False, widget=forms.HiddenInput)
    nome_completo = forms.CharField(max_length=150, label="Nome completo")
    email = forms.EmailField(max_length=150, label="E-mail")
    cpf = forms.CharField(max_length=14, label="CPF")
    telefone = forms.CharField(max_length=20, label="Telefone ou WhatsApp")
    endereco = forms.CharField(
        max_length=255,
        label="Endereço",
        required=False,
        widget=forms.TextInput(attrs={"autocomplete": "street-address"}),
    )

    class Meta(UserCreationForm.Meta):
        model = get_user_model()
        fields = ("username",)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.order_fields(
            (
                "nome_completo",
                "email",
                "cpf",
                "telefone",
                "endereco",
                "password1",
                "password2",
                "username",
            )
        )
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "form-control")
        self.fields["username"].widget = forms.HiddenInput()
        self.fields["password1"].label = "Senha"
        self.fields["password2"].label = "Confirmar senha"
        self.fields["nome_completo"].widget.attrs["autocomplete"] = "name"
        self.fields["email"].widget.attrs["autocomplete"] = "email"
        self.fields["telefone"].widget.attrs["autocomplete"] = "tel"

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        User = get_user_model()
        if User.objects.filter(email__iexact=email).exists() or User.objects.filter(
            username__iexact=email
        ).exists():
            raise ValidationError("Já existe uma conta com este e-mail.")
        if Tutor.objects.filter(email__iexact=email).exists():
            raise ValidationError("Já existe um cadastro com este e-mail.")
        return email

    def clean_cpf(self):
        cpf = self.cleaned_data["cpf"].strip()
        if Tutor.objects.filter(cpf=cpf).exists():
            raise ValidationError("Já existe um cadastro com este CPF.")
        return cpf


class BaseModelForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields.pop("ativo", None)
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "form-control")


class TutorForm(BaseModelForm):
    class Meta:
        model = Tutor
        fields = ["nome_completo", "cpf", "telefone", "email", "endereco", "ativo"]


class EquipeForm(forms.ModelForm):
    email = forms.EmailField(label="E-mail")
    perfil = forms.ChoiceField(
        label="Função",
        choices=tuple(choice for choice in Usuario.PERFIS if choice[0] != "Tutor"),
    )
    senha = forms.CharField(
        label="Senha",
        widget=forms.PasswordInput,
        required=False,
        help_text="Obrigatória para novos integrantes; deixe em branco para manter a senha atual.",
    )
    confirmar_senha = forms.CharField(
        label="Confirmar senha",
        widget=forms.PasswordInput,
        required=False,
    )

    class Meta:
        model = Usuario
        fields = ["nome_completo", "perfil", "registro_profissional", "ativo"]
        labels = {
            "nome_completo": "Nome completo",
            "registro_profissional": "Registro profissional",
            "ativo": "Ativo",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.order_fields(
            (
                "nome_completo",
                "email",
                "perfil",
                "registro_profissional",
                "ativo",
                "senha",
                "confirmar_senha",
            )
        )
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "form-control")
        if self.instance.pk:
            self.initial["email"] = self.instance.user.email
        else:
            self.fields["ativo"].initial = True
            self.fields["senha"].required = True
            self.fields["confirmar_senha"].required = True

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        User = get_user_model()
        users = User.objects.filter(
            Q(email__iexact=email)
            | Q(username__iexact=email)
        )
        if self.instance.pk:
            users = users.exclude(pk=self.instance.user_id)
        if users.exists():
            raise ValidationError("Já existe uma conta com este e-mail.")
        if Tutor.objects.filter(email__iexact=email).exists():
            raise ValidationError("Já existe um cadastro com este e-mail.")
        return email

    def clean(self):
        cleaned = super().clean()
        senha = cleaned.get("senha")
        confirmar_senha = cleaned.get("confirmar_senha")
        if (senha or confirmar_senha) and senha != confirmar_senha:
            self.add_error("confirmar_senha", "As senhas não coincidem.")
        if senha:
            User = get_user_model()
            user = User(
                username=cleaned.get("email", ""),
                email=cleaned.get("email", ""),
                first_name=cleaned.get("nome_completo", ""),
            )
            try:
                validate_password(senha, user=user)
            except ValidationError as error:
                self.add_error("senha", error)

        if (
            self.instance.pk
            and self.instance.perfil == "Administrador"
            and self.instance.ativo
            and (
                cleaned.get("perfil") != "Administrador"
                or not cleaned.get("ativo")
            )
            and not Usuario.objects.filter(
                perfil="Administrador",
                ativo=True,
            ).exclude(pk=self.instance.pk).exists()
        ):
            self.add_error(
                "ativo" if not cleaned.get("ativo") else "perfil",
                "Mantenha ao menos um administrador ativo na equipe.",
            )
        return cleaned


class AnimalForm(BaseModelForm):
    OUTRA_ESPECIE = "__outra__"
    SEXOS = (
        ("Macho", "Macho"),
        ("Fêmea", "Fêmea"),
    )
    ESPECIES = (
        ("Cachorro", "Cachorro"),
        ("Gato", "Gato"),
        ("Hamster", "Hamster"),
        ("Porquinho da Índia", "Porquinho da Índia"),
        ("Pássaro", "Pássaro"),
        (OUTRA_ESPECIE, "Outros"),
    )

    especie = forms.ChoiceField(label="Espécie", choices=ESPECIES)
    sexo = forms.ChoiceField(label="Sexo", choices=SEXOS)
    especie_outro = forms.CharField(
        label="Qual espécie?",
        max_length=60,
        required=False,
    )

    class Meta:
        model = Animal
        fields = ["tutor", "nome", "especie", "raca", "sexo", "data_nascimento", "idade_aproximada", "observacoes", "ativo"]
        labels = {
            "data_nascimento": "data de nascimento ou acolhimento",
        }
        widgets = {
            "data_nascimento": forms.DateInput(
                format="%Y-%m-%d",
                attrs={"type": "date"},
            )
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        especies_padrao = {value for value, _ in self.ESPECIES[:-1]}
        if self.instance.pk and self.instance.especie not in especies_padrao:
            self.initial["especie"] = self.OUTRA_ESPECIE
            self.initial["especie_outro"] = self.instance.especie

    def clean(self):
        cleaned = super().clean()
        if cleaned.get("especie") == self.OUTRA_ESPECIE:
            especie_outro = cleaned.get("especie_outro", "").strip()
            if especie_outro:
                cleaned["especie"] = especie_outro
            elif not self.has_error("especie_outro"):
                self.add_error("especie_outro", "Informe a espécie.")
        return cleaned


class AgendamentoForm(BaseModelForm):
    class Meta:
        model = Agendamento
        fields = ["animal", "veterinario", "recepcionista", "data_hora_inicio", "data_hora_fim", "motivo", "status", "observacoes"]
        widgets = {
            "data_hora_inicio": forms.DateTimeInput(
                format="%Y-%m-%dT%H:%M",
                attrs={"type": "datetime-local"},
            ),
            "data_hora_fim": forms.DateTimeInput(
                format="%Y-%m-%dT%H:%M",
                attrs={"type": "datetime-local"},
            ),
        }

    def __init__(self, *args, recepcionista_atual=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.recepcionista_atual = None
        self.fields["veterinario"].queryset = Usuario.objects.filter(
            perfil="Veterinário"
        )
        self.fields["recepcionista"].queryset = Usuario.objects.filter(
            perfil="Recepcionista"
        )
        if recepcionista_atual is not None:
            self.recepcionista_atual = Usuario.objects.filter(
                user=recepcionista_atual,
                perfil="Recepcionista",
                ativo=True,
            ).first()
            if self.recepcionista_atual:
                self.fields["recepcionista"].queryset = (
                    self.fields["recepcionista"].queryset.filter(
                        pk=self.recepcionista_atual.pk
                    )
                )
                self.initial["recepcionista"] = self.recepcionista_atual.pk

    def save(self, commit=True):
        agendamento = super().save(commit=False)
        if self.recepcionista_atual:
            agendamento.recepcionista = self.recepcionista_atual
        if commit:
            agendamento.save()
            self.save_m2m()
        return agendamento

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

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["agendamento"].queryset = Agendamento.objects.select_related(
            "animal__tutor",
            "veterinario",
        )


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


class SolicitacaoAgendamentoForm(forms.ModelForm):
    DURACOES = ((30, "30 minutos"), (60, "1 hora"), (90, "1 hora e 30 minutos"))
    duracao = forms.TypedChoiceField(
        label="Duração",
        choices=DURACOES,
        coerce=int,
        initial=30,
    )

    class Meta:
        model = Agendamento
        fields = ["animal", "veterinario", "data_hora_inicio", "duracao", "motivo"]
        widgets = {
            "data_hora_inicio": forms.DateTimeInput(
                format="%Y-%m-%dT%H:%M",
                attrs={"type": "datetime-local"},
            ),
            "motivo": forms.Textarea(attrs={"rows": 3, "placeholder": "Ex.: consulta de rotina, vacinação ou retorno"}),
        }

    def __init__(self, *args, tutor=None, **kwargs):
        super().__init__(*args, **kwargs)
        if tutor is not None:
            self.fields["animal"].queryset = Animal.objects.filter(tutor=tutor, ativo=True)
        self.fields["veterinario"].queryset = Usuario.objects.filter(
            perfil="Veterinário",
            ativo=True,
        ).order_by("nome_completo")
        self.fields["animal"].label = "Meu animal"
        self.fields["veterinario"].label = "Veterinário"
        self.fields["data_hora_inicio"].label = "Data e horário"
        self.fields["motivo"].label = "Motivo da visita"
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "portal-form-control")

    def clean(self):
        cleaned = super().clean()
        inicio = cleaned.get("data_hora_inicio")
        fim = None
        duracao = cleaned.get("duracao")
        veterinario = cleaned.get("veterinario")
        if inicio:
            if timezone.is_naive(inicio):
                inicio = timezone.make_aware(inicio, timezone.get_current_timezone())
                cleaned["data_hora_inicio"] = inicio
            if inicio <= timezone.now():
                self.add_error("data_hora_inicio", "Escolha uma data e horário futuros.")
            if duracao:
                fim = inicio + timedelta(minutes=duracao)
        if inicio and fim and veterinario:
            conflitos = Agendamento.objects.filter(
                veterinario=veterinario,
                status__in=["Agendado", "Confirmado"],
                data_hora_inicio__lt=fim,
                data_hora_fim__gt=inicio,
            )
            if conflitos.exists():
                self.add_error("data_hora_inicio", "Este veterinário já possui um agendamento nesse horário.")
        cleaned["data_hora_fim"] = fim
        return cleaned

    def save(self, commit=True):
        agendamento = super().save(commit=False)
        agendamento.data_hora_fim = self.cleaned_data["data_hora_fim"]
        agendamento.status = "Agendado"
        if commit:
            agendamento.save()
        return agendamento
