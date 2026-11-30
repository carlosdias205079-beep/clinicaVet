from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Tutor, Usuario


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
