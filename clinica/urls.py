from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("cadastro/", views.cadastro, name="cadastro"),
    path("portal/", views.portal, name="portal-cliente"),
    path("portal/agendamento/<int:pk>/cancelar/", views.cancelar_agendamento_portal, name="portal-cancelar-agendamento"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("<slug:recurso>/", views.crud_list, name="crud-list"),
    path("<slug:recurso>/novo/", views.crud_create, name="crud-create"),
    path("<slug:recurso>/<int:pk>/editar/", views.crud_update, name="crud-update"),
    path("<slug:recurso>/<int:pk>/excluir/", views.crud_delete, name="crud-delete"),
]
