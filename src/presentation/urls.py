from django.urls import path

from . import views

urlpatterns = [
    path("", views.login_view, name="login"),
    path("inicio/", views.inicio_view, name="inicio"),
    path("sair/", views.sair_view, name="sair"),
    path("consulta/", views.consulta_itens_view, name="consulta_itens"),
    path("itens/<int:id_objeto>/", views.detalhe_item_view, name="detalhe_item"),
    path("itens/<int:id_objeto>/editar/", views.editar_objeto_view, name="editar_objeto"),
    path("itens/<int:id_objeto>/historico/", views.historico_item_view, name="historico_item"),
    path(
        "consultar-historico/",
        views.historico_geral_view,
        name="consulta_historico_geral",
    ),
    path(
        "itens/<int:id_objeto>/situacao/",
        views.alterar_situacao_view,
        name="alterar_situacao",
    ),
    path(
        "itens/<int:id_objeto>/situacao/<str:situacao_nova>/",
        views.alterar_situacao_view,
        name="alterar_situacao_forcada",
    ),
    path("registrar-objeto/", views.registrar_objeto_view, name="registrar_objeto"),
    path("registros-pendentes/", views.registros_pendentes_view, name="registros_pendentes"),
    path(
        "registros-pendentes/<int:id_objeto>/confirmar/",
        views.confirmar_registro_view,
        name="confirmar_registro",
    ),
    path(
        "registros-pendentes/<int:id_objeto>/recusar/",
        views.recusar_registro_view,
        name="recusar_registro",
    ),
    path("registrar-devolucao/", views.registrar_devolucao_view, name="registrar_devolucao"),
    path(
        "itens/<int:id_objeto>/devolucao/",
        views.formulario_devolucao_view,
        name="formulario_devolucao",
    ),
    path(
        "itens/<int:id_objeto>/devolucao/confirmar/",
        views.confirmar_devolucao_view,
        name="confirmar_devolucao",
    ),
    path(
        "itens/<int:id_objeto>/devolucao/concluida/",
        views.devolucao_concluida_view,
        name="devolucao_concluida",
    ),
]
