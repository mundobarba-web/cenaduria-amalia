
from django.urls import path
from . import views

urlpatterns = [
    # Inicio de sesión y registro
    path("", views.login_view, name="login"),
    path("login/", views.login_view, name="login_post"),
    path("registro/", views.registro_view, name="registro"),

    # Páginas de clientes
    path("inicio/", views.inicio, name="inicio"),
    path("mi-perfil/", views.mi_perfil, name="mi_perfil"),
    path("menu/", views.menu, name="menu"),
    path("horario/", views.horario, name="horario"),
    path("contacto/", views.contacto, name="contacto"),
    path("opiniones/", views.opiniones, name="opiniones"),

    # Administración
    path(
        "administracion/",
        views.panel_administrador,
        name="panel_administrador"
    ),
    path(
        "administracion/platillos/",
        views.administrar_platillos,
        name="administrar_platillos"
    ),
    path(
        "administracion/agregar-producto/",
        views.agregar_producto,
        name="agregar_producto"
    ),
    path(
        "administracion/editar-producto/<int:producto_id>/",
        views.editar_producto,
        name="editar_producto"
    ),
    path(
        "administracion/horario/",
        views.editar_horario,
        name="editar_horario"
    ),
    path(
        "administracion/telefonos/",
        views.editar_telefonos,
        name="editar_telefonos"
    ),
    path(
        "administracion/opiniones/",
        views.administrar_opiniones,
        name="administrar_opiniones"
    ),

    # Cerrar sesión
    path(
        "cerrar-sesion/",
        views.cerrar_sesion,
        name="cerrar_sesion"
    ),
]
