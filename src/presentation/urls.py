from django.urls import path

from . import views

urlpatterns = [
    path("", views.login_view, name="login"),
    path("inicio/", views.inicio_view, name="inicio"),
    path("sair/", views.sair_view, name="sair"),
    path("consulta/", views.consulta_itens_view, name="consulta_itens"),
    path("itens/<int:id_objeto>/", views.detalhe_item_view, name="detalhe_item"),
    path("registrar-objeto/", views.registrar_objeto_view, name="registrar_objeto"),
    path("registros-pendentes/", views.registros_pendentes_view, name="registros_pendentes"),
    path(
        "registros-pendentes/<int:id_objeto>/confirmar/",
        views.confirmar_registro_view,
        name="confirmar_registro",
    ),
    path("registrar-devolucao/", views.registrar_devolucao_view, name="registrar_devolucao"),
]
