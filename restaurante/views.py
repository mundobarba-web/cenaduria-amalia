
from decimal import Decimal, InvalidOperation
from datetime import time

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.views.decorators.http import require_POST
from django.utils import timezone

from .models import (
    Producto,
    ConfiguracionRestaurante,
    PerfilCliente,
    Opinion
)


# COMPROBAR SI EL USUARIO ES ADMINISTRADOR
def es_administrador(user):
    return user.is_authenticated and user.is_staff


# OBTENER O CREAR LA CONFIGURACIÓN DEL RESTAURANTE
def obtener_configuracion():
    configuracion = ConfiguracionRestaurante.objects.first()

    if configuracion is None:
        configuracion = ConfiguracionRestaurante.objects.create()

    return configuracion


# INICIO DE SESIÓN
def login_view(request):
    if request.method == "POST":
        usuario = request.POST.get("usuario", "").strip()
        password = request.POST.get("password", "")

        user = authenticate(
            request,
            username=usuario,
            password=password
        )

        if user is not None:
            login(request, user)
            return redirect("inicio")

        return render(request, "restaurante/login.html", {
            "error": "Usuario o contraseña incorrectos."
        })

    return render(request, "restaurante/login.html")


# REGISTRO DE CLIENTES CON EDAD
def registro_view(request):
    if request.method == "POST":
        nombre = request.POST.get("nombre", "").strip()
        usuario = request.POST.get("usuario", "").strip()
        correo = request.POST.get("correo", "").strip()
        edad_texto = request.POST.get("edad", "").strip()
        password = request.POST.get("password", "")
        confirmar = request.POST.get("confirmar", "")

        if not all([
            nombre, usuario, correo, edad_texto,
            password, confirmar
        ]):
            return render(request, "restaurante/registro.html", {
                "error": "Completa todos los campos."
            })

        try:
            edad = int(edad_texto)

            if edad < 13 or edad > 120:
                raise ValueError

        except ValueError:
            return render(request, "restaurante/registro.html", {
                "error": "La edad debe estar entre 13 y 120 años."
            })

        if password != confirmar:
            return render(request, "restaurante/registro.html", {
                "error": "Las contraseñas no coinciden."
            })

        if len(password) < 8:
            return render(request, "restaurante/registro.html", {
                "error": "La contraseña debe tener al menos 8 caracteres."
            })

        if User.objects.filter(username=usuario).exists():
            return render(request, "restaurante/registro.html", {
                "error": "Ese nombre de usuario ya está ocupado."
            })

        if User.objects.filter(email__iexact=correo).exists():
            return render(request, "restaurante/registro.html", {
                "error": "Ese correo ya está registrado."
            })

        nuevo_usuario = User.objects.create_user(
            username=usuario,
            email=correo,
            password=password,
            first_name=nombre,
            is_staff=False,
            is_superuser=False
        )

        PerfilCliente.objects.create(
            usuario=nuevo_usuario,
            edad=edad
        )

        messages.success(
            request,
            "Tu cuenta se creó correctamente. Ya puedes iniciar sesión."
        )

        return redirect("login")

    return render(request, "restaurante/registro.html")


# PÁGINA PRINCIPAL PARA CLIENTES
@login_required(login_url="login")
def inicio(request):
    productos = Producto.objects.filter(
        disponible=True
    ).order_by("nombre")

    configuracion = obtener_configuracion()

    ahora = timezone.localtime()
    dia = ahora.weekday()
    hora = ahora.time()

    dias_abiertos = [0, 3, 4, 5, 6]

    hora_inicio = time(19, 30)
    hora_solo_llevar = time(23, 0)

    if dia in dias_abiertos:
        if hora >= hora_inicio and hora < hora_solo_llevar:
            estado = "abierto"
        elif hora >= hora_solo_llevar:
            estado = "solo_llevar"
        else:
            estado = "cerrado"
    else:
        estado = "cerrado"

    return render(request, "restaurante/inicio.html", {
        "productos": productos,
        "configuracion": configuracion,
        "estado": estado
    })


# PANEL DEL ADMINISTRADOR
@login_required(login_url="login")
@user_passes_test(es_administrador, login_url="login")
def panel_administrador(request):
    total_opiniones = Opinion.objects.count()

    return render(
        request,
        "restaurante/panel_administrador.html",
        {
            "total_opiniones": total_opiniones
        }
    )


# LISTAR PLATILLOS
@login_required(login_url="login")
@user_passes_test(es_administrador, login_url="login")
def administrar_platillos(request):
    productos = Producto.objects.all().order_by("nombre")

    return render(request, "restaurante/administrar_platillos.html", {
        "productos": productos
    })


# AGREGAR PLATILLOS
@login_required(login_url="login")
@user_passes_test(es_administrador, login_url="login")
def agregar_producto(request):
    error = None

    if request.method == "POST":
        nombre = request.POST.get("nombre", "").strip()
        descripcion = request.POST.get("descripcion", "").strip()
        precio_texto = request.POST.get("precio", "").strip()
        imagen = request.FILES.get("imagen")

        if not nombre or not precio_texto:
            error = "El nombre y el precio son obligatorios."

        else:
            try:
                precio = Decimal(precio_texto)

                if not precio.is_finite() or precio < 0:
                    raise InvalidOperation

            except (InvalidOperation, ValueError):
                error = "Escribe un precio válido."

            else:
                Producto.objects.create(
                    nombre=nombre,
                    descripcion=descripcion,
                    precio=precio,
                    imagen=imagen
                )

                messages.success(
                    request,
                    "El platillo se agregó correctamente."
                )

                return redirect("agregar_producto")

    productos = Producto.objects.all().order_by("nombre")

    return render(request, "restaurante/agregar_producto.html", {
        "productos": productos,
        "error": error
    })


# EDITAR UN PLATILLO EXISTENTE
@login_required(login_url="login")
@user_passes_test(es_administrador, login_url="login")
def editar_producto(request, producto_id):
    producto = get_object_or_404(Producto, pk=producto_id)

    if request.method == "POST":
        nombre = request.POST.get("nombre", "").strip()
        descripcion = request.POST.get("descripcion", "").strip()
        precio_texto = request.POST.get("precio", "").strip()
        disponible = request.POST.get("disponible") == "on"
        imagen = request.FILES.get("imagen")

        if not nombre or not precio_texto:
            return render(request, "restaurante/editar_producto.html", {
                "producto": producto,
                "error": "El nombre y el precio son obligatorios."
            })

        try:
            precio = Decimal(precio_texto)

            if not precio.is_finite() or precio < 0:
                raise InvalidOperation

        except (InvalidOperation, ValueError):
            return render(request, "restaurante/editar_producto.html", {
                "producto": producto,
                "error": "Escribe un precio válido."
            })

        producto.nombre = nombre
        producto.descripcion = descripcion
        producto.precio = precio
        producto.disponible = disponible

        if imagen:
            producto.imagen = imagen

        producto.save()

        messages.success(
            request,
            "El platillo se actualizó correctamente."
        )

        return redirect("agregar_producto")

    return render(request, "restaurante/editar_producto.html", {
        "producto": producto
    })


# EDITAR HORARIO
@login_required(login_url="login")
@user_passes_test(es_administrador, login_url="login")
def editar_horario(request):
    configuracion = obtener_configuracion()

    if request.method == "POST":
        horario_nuevo = request.POST.get("horario", "").strip()

        if not horario_nuevo:
            messages.error(request, "El horario no puede quedar vacío.")
        else:
            configuracion.horario = horario_nuevo
            configuracion.save()

            messages.success(
                request,
                "El horario se guardó correctamente."
            )

            return redirect("editar_horario")

    return render(request, "restaurante/editar_horario.html", {
        "configuracion": configuracion
    })


# EDITAR TELÉFONOS
@login_required(login_url="login")
@user_passes_test(es_administrador, login_url="login")
def editar_telefonos(request):
    configuracion = obtener_configuracion()

    if request.method == "POST":
        configuracion.telefono_ordenes = request.POST.get(
            "telefono_ordenes", ""
        ).strip()

        configuracion.telefono_repartidor = request.POST.get(
            "telefono_repartidor", ""
        ).strip()

        configuracion.save()

        messages.success(
            request,
            "Los teléfonos se guardaron correctamente."
        )

        return redirect("editar_telefonos")

    return render(request, "restaurante/editar_telefonos.html", {
        "configuracion": configuracion
    })


# CERRAR SESIÓN
@login_required(login_url="login")
@require_POST
def cerrar_sesion(request):
    logout(request)

    messages.success(
        request,
        "Has cerrado sesión correctamente."
    )

    return redirect("login")


# PÁGINA DEL MENÚ
@login_required(login_url="login")
def menu(request):
    productos = Producto.objects.filter(
        disponible=True
    ).order_by("nombre")

    return render(request, "restaurante/menu.html", {
        "productos": productos
    })


# PÁGINA DE HORARIOS
@login_required(login_url="login")
def horario(request):
    configuracion = obtener_configuracion()

    return render(request, "restaurante/horario.html", {
        "configuracion": configuracion
    })


# PÁGINA DE CONTACTO
@login_required(login_url="login")
def contacto(request):
    configuracion = obtener_configuracion()

    return render(request, "restaurante/contacto.html", {
        "configuracion": configuracion
    })


# PÁGINA DE OPINIONES PARA CLIENTES
@login_required(login_url="login")
def opiniones(request):

    if request.method == "POST":
        comentario = request.POST.get("comentario", "").strip()

        if not comentario:
            messages.error(
                request,
                "Escribe una opinión antes de enviarla."
            )

        elif len(comentario) > 2000:
            messages.error(
                request,
                "Tu opinión no puede superar los 2000 caracteres."
            )

        else:
            Opinion.objects.create(
                cliente=request.user,
                comentario=comentario
            )

            messages.success(
                request,
                "¡Tu opinión se envió correctamente!"
            )

            return redirect("opiniones")

    opiniones_recibidas = Opinion.objects.select_related(
        "cliente"
    ).order_by("-fecha")

    return render(request, "restaurante/opiniones.html", {
        "opiniones": opiniones_recibidas
    })


# OPINIONES RECIBIDAS EN LA ADMINISTRACIÓN
@login_required(login_url="login")
@user_passes_test(es_administrador, login_url="login")
def administrar_opiniones(request):

    opiniones_recibidas = Opinion.objects.select_related(
        "cliente"
    ).order_by("-fecha")

    return render(
        request,
        "restaurante/administrar_opiniones.html",
        {
            "opiniones": opiniones_recibidas
        }
    )


# PERFIL DEL CLIENTE
@login_required(login_url="login")
def mi_perfil(request):
    perfil, creado = PerfilCliente.objects.get_or_create(
        usuario=request.user
    )

    opiniones_cliente = Opinion.objects.filter(
        cliente=request.user
    ).order_by("-fecha")

    if request.method == "POST":
        nombre = request.POST.get("nombre", "").strip()
        correo = request.POST.get("correo", "").strip()
        edad_texto = request.POST.get("edad", "").strip()
        password = request.POST.get("password", "")
        confirmar = request.POST.get("confirmar", "")

        if not nombre or not correo or not edad_texto:
            return render(request, "restaurante/mi_perfil.html", {
                "perfil": perfil,
                "opiniones": opiniones_cliente,
                "error": "Completa el nombre, correo y edad."
            })

        try:
            edad = int(edad_texto)

            if edad < 13 or edad > 120:
                raise ValueError

        except ValueError:
            return render(request, "restaurante/mi_perfil.html", {
                "perfil": perfil,
                "opiniones": opiniones_cliente,
                "error": "La edad debe estar entre 13 y 120 años."
            })

        if User.objects.filter(
            email__iexact=correo
        ).exclude(pk=request.user.pk).exists():
            return render(request, "restaurante/mi_perfil.html", {
                "perfil": perfil,
                "opiniones": opiniones_cliente,
                "error": "Ese correo ya está registrado."
            })

        if password or confirmar:
            if password != confirmar:
                return render(request, "restaurante/mi_perfil.html", {
                    "perfil": perfil,
                    "opiniones": opiniones_cliente,
                    "error": "Las contraseñas no coinciden."
                })

            if len(password) < 8:
                return render(request, "restaurante/mi_perfil.html", {
                    "perfil": perfil,
                    "opiniones": opiniones_cliente,
                    "error": "La contraseña debe tener al menos 8 caracteres."
                })

            request.user.set_password(password)

        request.user.first_name = nombre
        request.user.email = correo
        request.user.save()

        perfil.edad = edad
        perfil.save()

        if password:
            update_session_auth_hash(request, request.user)

        messages.success(
            request,
            "Tus datos se actualizaron correctamente."
        )

        return redirect("mi_perfil")

    return render(request, "restaurante/mi_perfil.html", {
        "perfil": perfil,
        "opiniones": opiniones_cliente
    })
