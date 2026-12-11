"""Funciones para registrar eventos de auditoría sin exponer el ORM al resto."""

from __future__ import annotations

from .models import Auditoria


def registrar(*, usuario, accion: str, recurso: str, recurso_id: int | None = None, ip: str | None = None) -> None:
    """Crea un registro de auditoría. Nunca lanza excepción al llamador."""
    try:
        Auditoria.objects.create(
            usuario=usuario,
            accion=accion,
            recurso=recurso,
            recurso_id=recurso_id,
            ip=ip,
        )
    except Exception:
        # La auditoría no debe interrumpir el flujo principal.
        import logging
        logging.getLogger("auditoria").exception("Error guardando evento de auditoría")
