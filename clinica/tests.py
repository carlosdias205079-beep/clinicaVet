from datetime import date, datetime

from django.contrib.auth import get_user_model
from django.test import SimpleTestCase, TestCase
from django.urls import reverse
from django.utils import timezone

from .forms import (
    AgendamentoForm, AnimalForm, AtendimentoForm, EquipeForm, MetodoPagamentoForm,
    ServicoForm, TutorForm,
)
from .models import Agendamento, Animal, MetodoPagamento, Servico, Tutor, Usuario
from .templatetags.clinica_tags import get_field


class PublicPagesTests(TestCase):
    def test_home_page_is_public_and_links_to_login(self):
        response = self.client.get(reverse("home"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Mais organização para cuidar")
        self.assertContains(response, reverse("login"))
        self.assertContains(response, reverse("cadastro"))

    def test_login_page_links_back_to_home(self):
        response = self.client.get(reverse("login"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, reverse("home"))

    def test_dashboard_still_requires_authentication(self):
        response = self.client.get(reverse("dashboard"))

        self.assertRedirects(
            response,
            f"{reverse('login')}?next={reverse('dashboard')}",
        )

    def test_tutor_can_register_with_a_limited_account(self):
        response = self.client.post(
            reverse("cadastro"),
            {
                "nome_completo": "Maria da Silva",
                "email": "MARIA@example.com",
                "cpf": "123.456.789-10",
                "telefone": "(11) 99999-9999",
                "endereco": "Rua das Flores",
                "password1": "Vet@2026-clinicaSafe",
                "password2": "Vet@2026-clinicaSafe",
                "perfil": "Administrador",
            },
        )

        self.assertRedirects(response, f"{reverse('login')}?cadastro=sucesso")
        user = get_user_model().objects.get(email="maria@example.com")
        self.assertEqual(user.username, "maria@example.com")
        self.assertFalse(user.is_staff)
        self.assertEqual(user.perfil_clinica.perfil, "Tutor")
        self.assertTrue(user.check_password("Vet@2026-clinicaSafe"))
        self.assertTrue(Tutor.objects.filter(email="maria@example.com").exists())

    def test_tutor_login_returns_to_public_home(self):
        user = get_user_model().objects.create_user(
            username="tutor@example.com",
            email="tutor@example.com",
            password="Vet@2026-clinicaSafe",
        )
        Usuario.objects.create(user=user, nome_completo="Tutor", perfil="Tutor")
        response = self.client.post(
            reverse("login"),
            {"username": "tutor@example.com", "password": "Vet@2026-clinicaSafe"},
        )

        self.assertRedirects(response, reverse("home"))

    def test_tutor_cannot_access_clinic_dashboard(self):
        user = get_user_model().objects.create_user(
            username="tutor@example.com",
            email="tutor@example.com",
            password="Vet@2026-clinicaSafe",
        )
        Usuario.objects.create(
            user=user,
            nome_completo="Tutor",
            perfil="Tutor",
        )
        self.client.force_login(user)

        response = self.client.get(reverse("dashboard"))

        self.assertEqual(response.status_code, 403)

    def test_administrator_can_manage_accounts_in_django_admin(self):
        user = get_user_model().objects.create_superuser(
            username="admin",
            email="admin@example.com",
            password="Vet@2026-clinicaSafe",
        )
        self.client.force_login(user)

        response = self.client.get(reverse("admin:auth_user_changelist"))

        self.assertEqual(response.status_code, 200)

    def test_non_admin_staff_cannot_manage_accounts(self):
        user = get_user_model().objects.create_user(
            username="vet",
            password="Vet@2026-clinicaSafe",
            is_staff=True,
        )
        Usuario.objects.create(
            user=user,
            nome_completo="Veterinário",
            perfil="Veterinário",
        )
        self.client.force_login(user)

        response = self.client.get(reverse("admin:auth_user_changelist"))

        self.assertEqual(response.status_code, 403)

    def test_authenticated_tutor_cannot_open_public_signup(self):
        user = get_user_model().objects.create_user(
            username="tutor.portal@example.com",
            email="tutor.portal@example.com",
            password="Vet@2026-clinicaSafe",
        )
        Usuario.objects.create(user=user, nome_completo="Tutor Portal", perfil="Tutor")
        Tutor.objects.create(
            nome_completo="Tutor Portal",
            cpf="222.333.444-55",
            telefone="11999998888",
            email="tutor.portal@example.com",
        )
        self.client.force_login(user)

        response = self.client.get(reverse("cadastro"))

        self.assertRedirects(response, reverse("portal-cliente"))

    def test_authenticated_staff_cannot_open_public_signup(self):
        user = get_user_model().objects.create_user(
            username="admin",
            password="Vet@2026-clinicaSafe",
            is_staff=True,
            is_superuser=True,
        )
        self.client.force_login(user)

        response = self.client.get(reverse("cadastro"))

        self.assertRedirects(response, reverse("dashboard"))


class ActiveStatusFormTests(TestCase):
    def setUp(self):
        self.tutor = Tutor.objects.create(
            nome_completo="Maria da Silva",
            cpf="123.456.789-10",
            telefone="11999999999",
            ativo=False,
        )
        self.animal = Animal.objects.create(
            tutor=self.tutor,
            nome="Rex",
            especie="Cachorro",
            sexo="Macho",
        )
        self.servico = Servico.objects.create(
            nome="Consulta de teste",
            categoria="Consulta",
            valor="100.00",
            ativo=False,
        )
        self.metodo_pagamento = MetodoPagamento.objects.create(
            nome="Método de teste",
            ativo=False,
        )

    def test_active_checkbox_is_not_shown_on_create_or_edit_forms(self):
        form_instances = (
            (TutorForm, self.tutor),
            (AnimalForm, self.animal),
            (ServicoForm, self.servico),
            (MetodoPagamentoForm, self.metodo_pagamento),
        )

        for form_class, instance in form_instances:
            with self.subTest(form=form_class.__name__):
                self.assertNotIn("ativo", form_class(instance=instance).fields)
                self.assertNotIn("ativo", form_class().fields)

    def test_new_tutor_defaults_to_active_without_submitting_status(self):
        form = TutorForm(
            data={
                "nome_completo": "João da Silva",
                "cpf": "987.654.321-00",
                "telefone": "11988887777",
                "email": "",
                "endereco": "",
            }
        )

        self.assertTrue(form.is_valid(), form.errors)
        tutor = form.save()

        self.assertTrue(tutor.ativo)

    def test_editing_tutor_preserves_existing_active_status(self):
        form = TutorForm(
            data={
                "nome_completo": "Maria Silva Atualizada",
                "cpf": self.tutor.cpf,
                "telefone": self.tutor.telefone,
                "email": "",
                "endereco": "",
            },
            instance=self.tutor,
        )

        self.assertTrue(form.is_valid(), form.errors)
        tutor = form.save()

        self.assertFalse(tutor.ativo)


class BooleanDisplayTests(SimpleTestCase):
    def test_boolean_fields_render_as_portuguese_yes_and_no(self):
        class Record:
            ativo = True
            inativo = False

        self.assertEqual(get_field(Record(), "ativo"), "Sim")
        self.assertEqual(get_field(Record(), "inativo"), "Não")


class AnimalSpeciesFormTests(TestCase):
    def setUp(self):
        self.tutor = Tutor.objects.create(
            nome_completo="Tutor de teste",
            cpf="321.654.987-00",
            telefone="11977776666",
        )

    def test_sex_is_a_dropdown_with_male_and_female_options(self):
        field = AnimalForm().fields["sexo"]

        self.assertEqual(field.widget.input_type, "select")
        self.assertEqual(
            list(field.choices),
            [("Macho", "Macho"), ("Fêmea", "Fêmea")],
        )

    def test_other_species_is_required_when_selected(self):
        form = AnimalForm(
            data={
                "tutor": self.tutor.pk,
                "nome": "Luna",
                "especie": AnimalForm.OUTRA_ESPECIE,
                "especie_outro": "",
                "sexo": "Fêmea",
            }
        )

        self.assertFalse(form.is_valid())
        self.assertIn("especie_outro", form.errors)

    def test_other_species_is_saved_as_the_animal_species(self):
        form = AnimalForm(
            data={
                "tutor": self.tutor.pk,
                "nome": "Luna",
                "especie": AnimalForm.OUTRA_ESPECIE,
                "especie_outro": "Iguana",
                "sexo": "Fêmea",
            }
        )

        self.assertTrue(form.is_valid(), form.errors)
        animal = form.save()

        self.assertEqual(animal.especie, "Iguana")

    def test_existing_custom_species_is_shown_in_other_field(self):
        animal = Animal.objects.create(
            tutor=self.tutor,
            nome="Luna",
            especie="Iguana",
            sexo="Fêmea",
        )
        form = AnimalForm(instance=animal)

        self.assertEqual(form["especie"].value(), AnimalForm.OUTRA_ESPECIE)
        self.assertEqual(form["especie_outro"].value(), "Iguana")

    def test_birth_date_renders_in_date_input_format_when_editing(self):
        animal = Animal.objects.create(
            tutor=self.tutor,
            nome="Rex",
            especie="Cachorro",
            sexo="Macho",
            data_nascimento=date(2020, 4, 5),
        )
        form = AnimalForm(instance=animal)

        self.assertIn('value="2020-04-05"', str(form["data_nascimento"]))


class TeamManagementTests(TestCase):
    def setUp(self):
        self.admin_user = get_user_model().objects.create_user(
            username="admin@example.com",
            email="admin@example.com",
            password="Vet@2026-clinicaSafe",
        )
        self.admin_profile = Usuario.objects.create(
            user=self.admin_user,
            nome_completo="Administradora",
            perfil="Administrador",
        )
        self.client.force_login(self.admin_user)

    def test_admin_can_view_team_page(self):
        response = self.client.get(reverse("equipe-list"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Novo integrante")

    def test_admin_can_create_staff_member_and_account(self):
        response = self.client.post(
            reverse("equipe-create"),
            {
                "nome_completo": "João da Silva",
                "email": "joao@example.com",
                "perfil": "Veterinário",
                "registro_profissional": "CRMV-123",
                "ativo": "on",
                "senha": "Vet@2026-clinicaSafe",
                "confirmar_senha": "Vet@2026-clinicaSafe",
            },
        )

        self.assertRedirects(response, reverse("equipe-list"))
        user = get_user_model().objects.get(username="joao@example.com")
        self.assertTrue(user.check_password("Vet@2026-clinicaSafe"))
        self.assertEqual(user.first_name, "João da Silva")
        self.assertEqual(user.perfil_clinica.perfil, "Veterinário")

    def test_non_admin_cannot_access_team_management(self):
        user = get_user_model().objects.create_user(
            username="vet@example.com",
            email="vet@example.com",
            password="Vet@2026-clinicaSafe",
        )
        Usuario.objects.create(
            user=user,
            nome_completo="Veterinário",
            perfil="Veterinário",
        )
        self.client.force_login(user)

        response = self.client.get(reverse("equipe-list"))

        self.assertEqual(response.status_code, 403)

    def test_edit_updates_login_email_and_deactivates_account(self):
        user = get_user_model().objects.create_user(
            username="recepcao@example.com",
            email="recepcao@example.com",
            password="Vet@2026-clinicaSafe",
        )
        integrante = Usuario.objects.create(
            user=user,
            nome_completo="Recepcionista",
            perfil="Recepcionista",
        )

        response = self.client.post(
            reverse("equipe-update", args=[integrante.pk]),
            {
                "nome_completo": "Recepcionista Atualizada",
                "email": "recepcao.nova@example.com",
                "perfil": "Recepcionista",
                "registro_profissional": "",
                "senha": "",
                "confirmar_senha": "",
            },
        )

        self.assertRedirects(response, reverse("equipe-list"))
        integrante.refresh_from_db()
        user.refresh_from_db()
        self.assertFalse(integrante.ativo)
        self.assertEqual(user.username, "recepcao.nova@example.com")
        self.assertEqual(user.email, "recepcao.nova@example.com")
        self.assertFalse(user.is_active)

    def test_last_active_admin_cannot_be_deactivated(self):
        response = self.client.post(
            reverse("equipe-update", args=[self.admin_profile.pk]),
            {
                "nome_completo": "Administradora",
                "email": "admin@example.com",
                "perfil": "Administrador",
                "registro_profissional": "",
                "senha": "",
                "confirmar_senha": "",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.admin_profile.refresh_from_db()
        self.assertTrue(self.admin_profile.ativo)
        self.assertContains(response, "Mantenha ao menos um administrador ativo")

    def test_password_confirmation_is_required_when_changing_password(self):
        user = get_user_model().objects.create_user(
            username="vet@example.com",
            email="vet@example.com",
            password="Vet@2026-clinicaSafe",
        )
        integrante = Usuario.objects.create(
            user=user,
            nome_completo="Veterinário",
            perfil="Veterinário",
        )
        form = EquipeForm(
            data={
                "nome_completo": "Veterinário",
                "email": "vet@example.com",
                "perfil": "Veterinário",
                "registro_profissional": "",
                "ativo": "on",
                "senha": "",
                "confirmar_senha": "Nova@Senha2026",
            },
            instance=integrante,
        )

        self.assertFalse(form.is_valid())
        self.assertIn("confirmar_senha", form.errors)


class AgendamentoDateTimeFormTests(TestCase):
    def setUp(self):
        user = get_user_model().objects.create_user(username="veterinario")
        veterinario = Usuario.objects.create(
            user=user,
            nome_completo="Veterinário de teste",
            perfil="Veterinário",
        )
        tutor = Tutor.objects.create(
            nome_completo="Tutor de teste",
            cpf="456.789.123-00",
            telefone="11966665555",
        )
        animal = Animal.objects.create(
            tutor=tutor,
            nome="Rex",
            especie="Cachorro",
            sexo="Macho",
        )
        self.agendamento = Agendamento.objects.create(
            animal=animal,
            veterinario=veterinario,
            data_hora_inicio=timezone.make_aware(datetime(2030, 5, 1, 10, 30)),
            data_hora_fim=timezone.make_aware(datetime(2030, 5, 1, 11, 30)),
        )

    def test_edit_fields_render_in_datetime_local_format(self):
        form = AgendamentoForm(instance=self.agendamento)

        self.assertIn(
            'value="2030-05-01T10:30"',
            str(form["data_hora_inicio"]),
        )
        self.assertIn(
            'value="2030-05-01T11:30"',
            str(form["data_hora_fim"]),
        )

    def test_atendimento_agendamento_option_shows_related_details(self):
        form = AtendimentoForm()

        self.assertIn(
            "Tutor de teste — Rex — Veterinário de teste — 01/05/2030 10:30",
            str(form["agendamento"]),
        )

    def test_edit_form_saves_changed_date_and_time(self):
        form = AgendamentoForm(
            data={
                "animal": self.agendamento.animal_id,
                "veterinario": self.agendamento.veterinario_id,
                "recepcionista": "",
                "data_hora_inicio": "2030-05-01T12:00",
                "data_hora_fim": "2030-05-01T13:00",
                "motivo": "",
                "status": "Agendado",
                "observacoes": "",
            },
            instance=self.agendamento,
        )

        self.assertTrue(form.is_valid(), form.errors)
        agendamento = form.save()

        self.assertEqual(
            timezone.localtime(agendamento.data_hora_inicio).strftime("%Y-%m-%dT%H:%M"),
            "2030-05-01T12:00",
        )
        self.assertEqual(
            timezone.localtime(agendamento.data_hora_fim).strftime("%Y-%m-%dT%H:%M"),
            "2030-05-01T13:00",
        )

    def test_staff_fields_only_offer_their_matching_profiles(self):
        recepcionista_user = get_user_model().objects.create_user(
            username="recepcionista",
        )
        recepcionista = Usuario.objects.create(
            user=recepcionista_user,
            nome_completo="Recepcionista de teste",
            perfil="Recepcionista",
        )
        administrador_user = get_user_model().objects.create_user(
            username="administrador",
        )
        Usuario.objects.create(
            user=administrador_user,
            nome_completo="Administrador de teste",
            perfil="Administrador",
        )

        form = AgendamentoForm()

        self.assertEqual(
            set(form.fields["veterinario"].queryset.values_list("perfil", flat=True)),
            {"Veterinário"},
        )
        self.assertEqual(
            set(form.fields["recepcionista"].queryset.values_list("perfil", flat=True)),
            {"Recepcionista"},
        )
        recepcionista_form = AgendamentoForm(recepcionista_atual=recepcionista_user)
        self.assertEqual(
            list(
                recepcionista_form.fields["recepcionista"].queryset.values_list(
                    "pk", flat=True
                )
            ),
            [recepcionista.pk],
        )

    def test_new_appointment_is_linked_to_logged_in_receptionist(self):
        recepcionista_user = get_user_model().objects.create_user(
            username="recepcionista",
        )
        recepcionista = Usuario.objects.create(
            user=recepcionista_user,
            nome_completo="Recepcionista de teste",
            perfil="Recepcionista",
        )
        self.client.force_login(recepcionista_user)

        response = self.client.post(
            reverse("crud-create", args=["agendamentos"]),
            {
                "animal": self.agendamento.animal_id,
                "veterinario": self.agendamento.veterinario_id,
                "data_hora_inicio": "2030-05-02T10:30",
                "data_hora_fim": "2030-05-02T11:30",
                "motivo": "Consulta agendada pela recepção",
                "status": "Agendado",
                "observacoes": "",
            },
        )

        self.assertRedirects(response, reverse("crud-list", args=["agendamentos"]))
        agendamento = Agendamento.objects.get(
            motivo="Consulta agendada pela recepção"
        )
        self.assertEqual(agendamento.recepcionista, recepcionista)
