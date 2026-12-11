from functools import wraps

from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import redirect_to_login
from django.db import transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone

from .forms import (
    CadastroTutorForm, EquipeForm, TutorForm, AnimalForm, AgendamentoForm, AtendimentoForm,
    VacinaForm, ExameForm, MetodoPagamentoForm, ServicoForm,
    AtendimentoServicoForm, PagamentoForm, SolicitacaoAgendamentoForm,
)
from .models import (
    Usuario, Tutor, Animal, Agendamento, Atendimento, Vacina, Exame,
    MetodoPagamento, Pagamento, Servico, AtendimentoServico,
)


def home(request):
    return render(request, "clinica/home.html")


def cadastro(request):
    if request.user.is_authenticated:
        perfil = getattr(request.user, "perfil_clinica", None)
        if perfil and perfil.perfil == "Tutor" and perfil.ativo:
            return redirect("portal-cliente")
        if request.user.is_staff or request.user.is_superuser:
            return redirect("dashboard")
        return redirect("home")

    form = CadastroTutorForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        with transaction.atomic():
            email = form.cleaned_data["email"]
            user = form.save(commit=False)
            user.username = email
            user.email = email
            user.first_name = form.cleaned_data["nome_completo"]
            user.save()
            Usuario.objects.create(
                user=user,
                nome_completo=form.cleaned_data["nome_completo"],
                perfil="Tutor",
            )
            Tutor.objects.create(
                nome_completo=form.cleaned_data["nome_completo"],
                cpf=form.cleaned_data["cpf"],
                telefone=form.cleaned_data["telefone"],
                email=email,
                endereco=form.cleaned_data["endereco"],
            )
        return redirect(f"{reverse('login')}?cadastro=sucesso")

    return render(request, "registration/cadastro.html", {"form": form})


def equipe_required(view_func):
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect_to_login(request.get_full_path(), reverse("login"))
        if request.user.is_staff or request.user.is_superuser or Usuario.objects.filter(
            user=request.user,
            perfil__in=("Administrador", "Veterinário", "Recepcionista"),
            ativo=True,
        ).exists():
            return view_func(request, *args, **kwargs)
        return render(request, "registration/acesso_negado.html", status=403)

    return _wrapped_view


def administrador_required(view_func):
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect_to_login(request.get_full_path(), reverse("login"))
        if request.user.is_superuser or Usuario.objects.filter(
            user=request.user,
            perfil="Administrador",
            ativo=True,
        ).exists():
            return view_func(request, *args, **kwargs)
        return render(request, "registration/acesso_negado.html", status=403)

    return _wrapped_view


@equipe_required
def dashboard(request):
    hoje = timezone.localdate()
    context = {
        "total_tutores": Tutor.objects.filter(ativo=True).count(),
        "total_animais": Animal.objects.filter(ativo=True).count(),
        "agendamentos_hoje": Agendamento.objects.filter(data_hora_inicio__date=hoje).exclude(status="Cancelado").count(),
        "atendimentos_mes": Atendimento.objects.filter(data_atendimento__month=hoje.month, data_atendimento__year=hoje.year).count(),
        "proximos_agendamentos": Agendamento.objects.select_related("animal", "veterinario").exclude(status__in=["Cancelado", "Concluído"]).order_by("data_hora_inicio")[:6],
        "ultimos_atendimentos": Atendimento.objects.select_related("animal", "veterinario").order_by("-data_atendimento")[:5],
    }
    return render(request, "clinica/dashboard.html", context)


@administrador_required
def equipe_list(request):
    search = request.GET.get("q", "").strip()
    equipe = Usuario.objects.select_related("user").exclude(perfil="Tutor")
    if search:
        equipe = equipe.filter(
            Q(nome_completo__icontains=search)
            | Q(user__email__icontains=search)
            | Q(perfil__icontains=search)
            | Q(registro_profissional__icontains=search)
        )
    return render(
        request,
        "clinica/equipe_list.html",
        {"equipe": equipe.order_by("nome_completo"), "search": search},
    )


@administrador_required
def equipe_form(request, pk=None):
    integrante = None
    if pk is not None:
        integrante = get_object_or_404(
            Usuario.objects.exclude(perfil="Tutor"),
            pk=pk,
        )

    form = EquipeForm(request.POST or None, instance=integrante)
    if request.method == "POST" and form.is_valid():
        with transaction.atomic():
            integrante = form.save(commit=False)
            dados = form.cleaned_data
            if integrante.pk:
                usuario = integrante.user
                usuario.username = dados["email"]
                usuario.email = dados["email"]
                usuario.first_name = dados["nome_completo"]
                usuario.is_active = dados["ativo"]
                if dados["senha"]:
                    usuario.set_password(dados["senha"])
            else:
                User = get_user_model()
                usuario = User(
                    username=dados["email"],
                    email=dados["email"],
                    first_name=dados["nome_completo"],
                    is_active=dados["ativo"],
                )
                usuario.set_password(dados["senha"])
                usuario.save()
                integrante.user = usuario
            usuario.save()
            integrante.save()
        messages.success(request, "Integrante da equipe salvo com sucesso.")
        return redirect("equipe-list")

    titulo = "Editar integrante" if integrante and integrante.pk else "Novo integrante"
    return render(
        request,
        "clinica/equipe_form.html",
        {"form": form, "titulo": titulo},
    )


def crud_config(model, form, title, fields):
    return {"model": model, "form_class": form, "title": title, "fields": fields}


CONFIGS = {
    "tutores": crud_config(Tutor, TutorForm, "Tutores", ["nome_completo", "cpf", "telefone", "email", "ativo"]),
    "animais": crud_config(Animal, AnimalForm, "Animais", ["nome", "especie", "raca", "sexo", "tutor", "ativo"]),
    "agendamentos": crud_config(Agendamento, AgendamentoForm, "Agendamentos", ["animal", "veterinario", "data_hora_inicio", "data_hora_fim", "status"]),
    "atendimentos": crud_config(Atendimento, AtendimentoForm, "Atendimentos", ["animal", "veterinario", "data_atendimento", "diagnostico", "status_financeiro"]),
    "vacinas": crud_config(Vacina, VacinaForm, "Vacinas", ["animal", "tipo_vacina", "data_aplicacao", "data_proxima_dose"]),
    "exames": crud_config(Exame, ExameForm, "Exames", ["animal", "tipo_exame", "data_solicitacao", "status"]),
    "metodos-pagamento": crud_config(MetodoPagamento, MetodoPagamentoForm, "Métodos de pagamento", ["nome", "permite_parcelamento", "max_parcelas", "ativo"]),
    "servicos": crud_config(Servico, ServicoForm, "Serviços", ["nome", "categoria", "valor", "duracao_minutos", "ativo"]),
    "itens-atendimento": crud_config(AtendimentoServico, AtendimentoServicoForm, "Serviços realizados", ["atendimento", "servico", "quantidade", "valor_total"]),
    "pagamentos": crud_config(Pagamento, PagamentoForm, "Pagamentos", ["atendimento", "tutor", "metodo_pagamento", "valor", "status"]),
}


@equipe_required
def crud_list(request, recurso):
    config = CONFIGS[recurso]
    search = request.GET.get("q", "").strip()
    queryset = config["model"].objects.all()
    if search:
        query = Q()
        for field in config["fields"]:
            try:
                model_field = config["model"]._meta.get_field(field)
                if model_field.get_internal_type() in ("CharField", "TextField", "DecimalField"):
                    query |= Q(**{f"{field}__icontains": search})
            except Exception:
                pass
        if query:
            queryset = queryset.filter(query).distinct()
    return render(request, "clinica/list.html", {"objetos": queryset, "config": config, "recurso": recurso, "search": search})


@equipe_required
def crud_create(request, recurso):
    config = CONFIGS[recurso]
    form_kwargs = {}
    if recurso == "agendamentos":
        form_kwargs["recepcionista_atual"] = request.user
    form = config["form_class"](request.POST or None, **form_kwargs)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, f"{config['title']} salvo com sucesso.")
        return redirect("crud-list", recurso=recurso)
    return render(request, "clinica/form.html", {"form": form, "config": config, "recurso": recurso, "titulo": f"Novo registro — {config['title']}"})


@equipe_required
def crud_update(request, recurso, pk):
    config = CONFIGS[recurso]
    obj = get_object_or_404(config["model"], pk=pk)
    form = config["form_class"](request.POST or None, instance=obj)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, f"{config['title']} atualizado com sucesso.")
        return redirect("crud-list", recurso=recurso)
    return render(request, "clinica/form.html", {"form": form, "config": config, "recurso": recurso, "titulo": f"Editar — {config['title']}"})


@equipe_required
def crud_delete(request, recurso, pk):
    config = CONFIGS[recurso]
    obj = get_object_or_404(config["model"], pk=pk)
    if request.method == "POST":
        try:
            obj.delete()
            messages.success(request, "Registro excluído com sucesso.")
        except Exception:
            messages.error(request, "Não foi possível excluir: o registro possui vínculos no sistema.")
        return redirect("crud-list", recurso=recurso)
    return render(request, "clinica/confirm_delete.html", {"obj": obj, "config": config, "recurso": recurso})


def obter_tutor_do_usuario(user):
    if not user.is_authenticated:
        return None
    perfil = getattr(user, "perfil_clinica", None)
    if not perfil or perfil.perfil != "Tutor" or not perfil.ativo:
        return None
    return (
        Tutor.objects.filter(email__iexact=user.email).first()
        or Tutor.objects.filter(nome_completo__iexact=perfil.nome_completo).first()
    )


def tutor_required(view_func):
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        tutor = obter_tutor_do_usuario(request.user)
        if not tutor:
            return render(request, "registration/acesso_negado.html", status=403)
        return view_func(request, *args, tutor=tutor, **kwargs)
    return _wrapped_view


@tutor_required
def portal(request, tutor=None):
    animais = Animal.objects.filter(tutor=tutor, ativo=True).prefetch_related(
        "vacinas", "exames"
    ).order_by("nome")
    agendamentos = Agendamento.objects.filter(
        animal__tutor=tutor,
    ).select_related("animal", "veterinario").order_by("-data_hora_inicio")

    proximos = agendamentos.filter(
        data_hora_inicio__gte=timezone.now(),
        status__in=["Agendado", "Confirmado"],
    ).order_by("data_hora_inicio")
    historico = Atendimento.objects.filter(animal__tutor=tutor).select_related(
        "animal", "veterinario"
    ).order_by("-data_atendimento")[:8]
    vacinas = Vacina.objects.filter(animal__tutor=tutor).select_related("animal").order_by("-data_aplicacao")[:10]
    exames = Exame.objects.filter(animal__tutor=tutor).select_related("animal").order_by("-data_solicitacao")[:10]

    form = SolicitacaoAgendamentoForm(tutor=tutor)
    if request.method == "POST":
        form = SolicitacaoAgendamentoForm(request.POST, tutor=tutor)
        if form.is_valid():
            agendamento = form.save()
            messages.success(request, f"Solicitação enviada para {agendamento.animal.nome}. Aguarde a confirmação da clínica.")
            return redirect("portal-cliente")

    context = {
        "tutor": tutor,
        "animais": animais,
        "proximos_agendamentos": proximos,
        "historico_atendimentos": historico,
        "vacinas": vacinas,
        "exames": exames,
        "agendamento_form": form,
        "total_animais": animais.count(),
    }
    return render(request, "clinica/portal.html", context)


@tutor_required
def cancelar_agendamento_portal(request, pk, tutor=None):
    agendamento = get_object_or_404(
        Agendamento,
        pk=pk,
        animal__tutor=tutor,
        status__in=["Agendado", "Confirmado"],
    )
    if request.method == "POST":
        agendamento.status = "Cancelado"
        agendamento.save(update_fields=["status"])
        messages.success(request, "Agendamento cancelado com sucesso.")
    return redirect("portal-cliente")
