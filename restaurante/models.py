from django.db import models
from django.contrib.auth.models import User


class Producto(models.Model):
    nombre = models.CharField(max_length=100)
    descripcion = models.TextField(blank=True)
    precio = models.DecimalField(max_digits=8, decimal_places=2)
    imagen = models.ImageField(
        upload_to="productos/",
        blank=True,
        null=True
    )
    disponible = models.BooleanField(default=True)

    def __str__(self):
        return self.nombre


class ConfiguracionRestaurante(models.Model):
    horario = models.TextField(
        default="Jueves a lunes, de 7:30 p. m. a 11:00 p. m. "
                "para cenar y pedir para llevar. De 11:00 p. m. "
                "a 12:00 a. m., solo para llevar."
    )
    telefono_ordenes = models.CharField(
        max_length=20,
        blank=True,
        default=""
    )
    telefono_repartidor = models.CharField(
        max_length=20,
        blank=True,
        default=""
    )

    def __str__(self):
        return "Configuración de Cenaduría Amalia"


class PerfilCliente(models.Model):
    usuario = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="perfil"
    )
    edad = models.PositiveSmallIntegerField(
        null=True,
        blank=True
    )

    def __str__(self):
        return f"Perfil de {self.usuario.username}"
    
class Opinion(models.Model):
    cliente = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="opiniones"
    )
    comentario = models.TextField()
    fecha = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Opinión de {self.cliente.username}"
