from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("cadastro/", views.cadastro, name="cadastro"),
    path("portal/", views.portal, name="portal-cliente"),
    path("portal/agendamento/<int:pk>/cancelar/", views.cancelar_agendamento_portal, name="portal-cancelar-agendamento"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("equipe/", views.equipe_list, name="equipe-list"),
    path("equipe/novo/", views.equipe_form, name="equipe-create"),
    path("equipe/<int:pk>/editar/", views.equipe_form, name="equipe-update"),
    path("<slug:recurso>/", views.crud_list, name="crud-list"),
    path("<slug:recurso>/novo/", views.crud_create, name="crud-create"),
    path("<slug:recurso>/<int:pk>/editar/", views.crud_update, name="crud-update"),
    path("<slug:recurso>/<int:pk>/excluir/", views.crud_delete, name="crud-delete"),
]
