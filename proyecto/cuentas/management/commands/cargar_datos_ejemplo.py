"""
Carga datos ficticios de ejemplo para pruebas y demostraciones.
Todos los nombres, documentos y datos son completamente inventados.

Uso:
    python manage.py cargar_datos_ejemplo
    python manage.py cargar_datos_ejemplo --limpiar   # borra y recrea
"""

import datetime

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.utils import timezone

from atenciones.models import Aprendiz, Atencion, Coordinacion, Seguimiento

Usuario = get_user_model()


class Command(BaseCommand):
    help = "Carga datos ficticios de ejemplo (ningún dato real)."

    def add_arguments(self, parser):
        parser.add_argument(
            "--limpiar",
            action="store_true",
            help="Elimina los datos de ejemplo antes de crearlos.",
        )

    def handle(self, *args, **options):
        if options["limpiar"]:
            Seguimiento.objects.all().delete()
            Atencion.objects.all().delete()
            Aprendiz.objects.all().delete()
            Coordinacion.objects.all().delete()
            Usuario.objects.filter(is_superuser=False).delete()
            self.stdout.write(self.style.WARNING("Datos eliminados."))

        # --- Coordinaciones ---
        coords = {}
        for nombre in ["Sistemas", "Contabilidad", "Diseño Gráfico", "Gestión Empresarial"]:
            c, _ = Coordinacion.objects.get_or_create(nombre=nombre, defaults={"activa": True})
            coords[nombre] = c

        # --- Usuarios ---
        def _usuario(username, nombre, rol, password="Demo-2026!"):
            u, created = Usuario.objects.get_or_create(
                username=username,
                defaults={"nombre_completo": nombre, "rol": rol},
            )
            if created:
                u.set_password(password)
                u.save()
            return u

        admin = _usuario("admin", "Administrador Demo", "ADMIN")
        coord = _usuario("coordinador", "Coordinadora Demo", "COORDINADOR")
        prof1 = _usuario("profesional1", "Andrea Ríos", "PROFESIONAL")
        prof2 = _usuario("profesional2", "Carlos Mendoza", "PROFESIONAL")

        # --- Aprendices (ficticios) ---
        aprendices_data = [
            ("CC", "10010001", "Laura",   "González Pérez",  "Sistemas",           "2460001"),
            ("CC", "10010002", "Andrés",  "Martínez López",  "Contabilidad",       "2460002"),
            ("TI", "10010003", "Sofía",   "Ramírez Torres",  "Diseño Gráfico",     "2460003"),
            ("CC", "10010004", "Miguel",  "Herrera Castro",  "Gestión Empresarial","2460004"),
            ("CC", "10010005", "Valentina","Suárez Moreno",  "Sistemas",           "2460005"),
            ("CE", "10010006", "James",   "Okafor Nwosu",    "Contabilidad",       "2460006"),
        ]
        aprendices = []
        for tipo, num, nombres, apellidos, coord_nombre, ficha in aprendices_data:
            a, _ = Aprendiz.objects.get_or_create(
                tipo_documento=tipo,
                numero_documento=num,
                defaults={
                    "nombres": nombres,
                    "apellidos": apellidos,
                    "programa": coord_nombre,
                    "ficha": ficha,
                    "coordinacion": coords[coord_nombre],
                    "autorizacion_datos_fecha": datetime.date(2026, 1, 15),
                },
            )
            aprendices.append(a)

        # --- Atenciones (fechas en el pasado) ---
        hoy = timezone.localdate()

        def _atencion(aprendiz, prof, dias, motivo, obs=""):
            fecha = hoy - datetime.timedelta(days=dias)
            at, _ = Atencion.objects.get_or_create(
                aprendiz=aprendiz,
                profesional=prof,
                fecha=fecha,
                motivo_consulta=motivo,
                defaults={
                    "coordinacion": aprendiz.coordinacion,
                    "observaciones": obs,
                },
            )
            return at

        at1 = _atencion(aprendices[0], prof1, 30, "Ansiedad académica",
                        "Se orienta sobre técnicas de manejo del estrés.")
        at2 = _atencion(aprendices[1], prof1, 25, "Dificultades económicas",
                        "Se remite a bienestar institucional.")
        at3 = _atencion(aprendices[2], prof2, 20, "Conflicto con compañeros",
                        "Se realiza mediación entre las partes.")
        at4 = _atencion(aprendices[3], prof2, 15, "Bajo rendimiento académico",
                        "Se establecen compromisos de mejora.")
        at5 = _atencion(aprendices[4], prof1, 10, "Ausencias injustificadas",
                        "Se notifica a coordinación académica.")
        at6 = _atencion(aprendices[0], prof1,  5, "Seguimiento ansiedad", "")

        # --- Seguimientos ---
        def _seguimiento(atencion, prof, dias, obs):
            fecha = hoy - datetime.timedelta(days=dias)
            Seguimiento.objects.get_or_create(
                atencion=atencion,
                profesional=prof,
                fecha=fecha,
                defaults={"observaciones": obs},
            )

        _seguimiento(at1, prof1, 20, "Aprendiz reporta mejora. Continúa con técnicas sugeridas.")
        _seguimiento(at1, prof1, 10, "Se cierra el proceso. Situación estabilizada.")
        _seguimiento(at2, prof1, 15, "Aprendiz accedió a apoyo de bienestar.")
        _seguimiento(at3, prof2, 10, "Conflicto resuelto. Se hace seguimiento preventivo.")

        self.stdout.write(self.style.SUCCESS(
            f"Datos de ejemplo cargados: "
            f"{Coordinacion.objects.count()} coordinaciones, "
            f"{Usuario.objects.count()} usuarios, "
            f"{Aprendiz.objects.count()} aprendices, "
            f"{Atencion.objects.count()} atenciones, "
            f"{Seguimiento.objects.count()} seguimientos."
        ))
        self.stdout.write("")
        self.stdout.write("Credenciales de ejemplo (contraseña: Demo-2026!):")
        self.stdout.write("  admin          → ADMIN")
        self.stdout.write("  coordinador    → COORDINADOR")
        self.stdout.write("  profesional1   → PROFESIONAL (Andrea Ríos)")
        self.stdout.write("  profesional2   → PROFESIONAL (Carlos Mendoza)")
