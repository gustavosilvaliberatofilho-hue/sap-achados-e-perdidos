from django.urls import path

from . import views

urlpatterns = [
    path("", views.login_view, name="login"),
    path("inicio/", views.inicio_view, name="inicio"),
    path("sair/", views.sair_view, name="sair"),
    path("registrar-objeto/", views.registrar_objeto_view, name="registrar_objeto"),
    path("registrar-devolucao/", views.registrar_devolucao_view, name="registrar_devolucao"),
]
