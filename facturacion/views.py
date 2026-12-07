from base.dashboard.comun import estado_vencimiento, formato_moneda, formato_numero, plural
from facturacion.models import METODO_CHOICES, Transaccion, DetallePago, Cargo
from django.contrib.admin.views.decorators import staff_member_required
from facturacion.tasks import procesar_envio_comprobando_whatsapp
from django.shortcuts import get_object_or_404, redirect, render
from django.db.models import IntegerField, Value, Case, When, Q
from redes.tasks import verificar_y_reactivar_instalacion
from django.db.models.functions import Coalesce, Concat
from django.utils.decorators import method_decorator
from django.template.loader import render_to_string
from unfold.widgets import BASE_INPUT_CLASSES
from django.utils.html import format_html
from django.http import HttpResponse
from clientes.models import Cliente
from django.contrib import messages
from django.utils import timezone
from django.db import transaction
from django.contrib import admin
from django.urls import reverse
from django.views import View
from functools import partial
from decimal import Decimal
import weasyprint

ESTADOS_PENDIENTES = ["pendiente", "parcial"]
LIMITE_COINCIDENCIAS = 10
METODOS_CAJA = [(valor, etiqueta) for valor, etiqueta in METODO_CHOICES if valor != "no aplica"]

@staff_member_required
def descargar_recibo_transaccion(request, trx_id):
    transaccion = get_object_or_404(Transaccion, pk=trx_id)
    html_string = render_to_string('facturacion/recibo_transaccion_pdf.html', {'transaccion': transaccion})
    html = weasyprint.HTML(string=html_string)
    pdf = html.write_pdf()

    response = HttpResponse(pdf, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="recibo_trx_{transaccion.pk}.pdf"'
    return response


def _cargos_pendientes(cliente):
    return Cargo.objects.filter(
        cliente=cliente,
        estado__in=ESTADOS_PENDIENTES,
    ).annotate(
        prioridad=Case(
            When(tipo_cargo="mensualidad", then=1),
            When(tipo_cargo="reconexion", then=2),
            When(tipo_cargo="instalacion", then=3),
            default=4,
            output_field=IntegerField(),
        ),
        referencia=Coalesce("fecha_vencimiento", "fecha_emision"),
    ).order_by("prioridad", "fecha_emision")


def _buscar_clientes(q):
    condicion = Q(nombre_completo__icontains=q) | Q(telefono__icontains=q)
    return Cliente.objects.annotate(
        nombre_completo=Concat("nombre", Value(" "), "apellido")
    ).filter(condicion).order_by("nombre", "apellido")


def _aviso_servicio(cliente, hoy):
    if cliente.instalaciones.filter(servicio_activo=False).exists():
        return {"variante": "danger", "texto": "Servicio suspendido; se reactiva al pagar"}
    por_suspender = cliente.instalaciones.filter(
        servicio_activo=True,
        cargos__tipo_cargo="mensualidad",
        cargos__estado__in=ESTADOS_PENDIENTES,
        cargos__fecha_vencimiento__lt=hoy,
    ).exists()
    if por_suspender:
        return {"variante": "warning", "texto": "Se suspende en la próxima ejecución (00:01)"}
    return None


def _url_cliente(cliente):
    return f"{reverse('portal_caja')}?cliente={cliente.pk}"


@method_decorator(staff_member_required, name="dispatch")
class PortalCajaView(View):
    @staticmethod
    def get(request, *args, **kwargs):
        context = admin.site.each_context(request)
        q = request.GET.get("q", "").strip()
        cliente_id = request.GET.get("cliente", "").strip()
        context.update({
            "title": "Caja rápida",
            "q": q,
            "clases_campo": " ".join(BASE_INPUT_CLASSES),
            "metodos": METODOS_CAJA,
        })

        cliente = None
        if cliente_id.isdigit():
            cliente = Cliente.objects.filter(pk=cliente_id).first()
        elif q:
            encontrados = list(_buscar_clientes(q)[:LIMITE_COINCIDENCIAS + 1])
            if len(encontrados) == 1:
                cliente = encontrados[0]
            else:
                context.update({
                    "coincidencias": [
                        {"cliente": encontrado, "href": _url_cliente(encontrado)}
                        for encontrado in encontrados[:LIMITE_COINCIDENCIAS]
                    ],
                    "hay_mas": len(encontrados) > LIMITE_COINCIDENCIAS,
                })

        if cliente:
            hoy = timezone.localdate()
            cargos = list(_cargos_pendientes(cliente))
            total = sum((cargo.saldo_pendiente for cargo in cargos), Decimal("0"))
            context.update({
                "cliente": cliente,
                "aviso": _aviso_servicio(cliente, hoy),
                "cargos": [
                    {
                        "nombre": f"{cargo.get_tipo_cargo_display()} #{cargo.pk}",
                        "emision": cargo.fecha_emision,
                        "estado": estado_vencimiento(hoy, cargo.referencia),
                        "monto": formato_moneda(cargo.saldo_pendiente),
                    }
                    for cargo in cargos
                ],
                "resumen_cargos": plural(len(cargos), "cargo pendiente", "cargos pendientes"),
                "total": total,
                "total_texto": formato_moneda(total),
                "total_entero": str(int(total)),
                "monto_sugerido": formato_numero(total),
            })

        return render(request, "admin/caja_portal.html", context)

    @staticmethod
    def post(request, *args, **kwargs):
        cliente_id = request.POST.get("cliente_id")
        monto_texto = request.POST.get("monto", "").strip()
        metodo = request.POST.get("metodo")

        if not cliente_id or not monto_texto:
            messages.error(request, "Faltan datos para registrar el pago.")
            return redirect("portal_caja")

        cliente = get_object_or_404(Cliente, pk=cliente_id)
        url_cliente = _url_cliente(cliente)

        if metodo not in dict(METODOS_CAJA):
            messages.error(request, "Elige un método de pago válido.")
            return redirect(url_cliente)

        digitos = monto_texto.replace(".", "")
        if not digitos.isdigit():
            messages.error(request, "El monto debe ser un número entero, sin centavos.")
            return redirect(url_cliente)

        monto_recibido = Decimal(digitos)
        if monto_recibido <= 0:
            messages.error(request, "El monto debe ser mayor a 0.")
            return redirect(url_cliente)

        esquema = request.tenant.schema_name
        with transaction.atomic():
            cargos = list(_cargos_pendientes(cliente).select_for_update())
            deuda_total = sum((cargo.saldo_pendiente for cargo in cargos), Decimal("0"))

            if monto_recibido > deuda_total:
                messages.error(
                    request,
                    f"El monto ingresado ({formato_moneda(monto_recibido)}) supera la deuda total del cliente ({formato_moneda(deuda_total)}).",
                )
                return redirect(url_cliente)

            transaccion = Transaccion.objects.create(
                cliente=cliente,
                monto_total=monto_recibido,
                metodo_pago=metodo,
                fecha_pago=timezone.localdate()
            )

            monto_restante = monto_recibido
            detalle_pagos_nuevos = []
            cargos_modificados = []

            for cargo in cargos:
                if monto_restante <= 0:
                    break

                saldo_previo = cargo.saldo_pendiente
                monto_a_aplicar = min(monto_restante, saldo_previo)

                cargo.saldo_pendiente -= monto_a_aplicar

                detalle_pagos_nuevos.append(DetallePago(
                    transaccion=transaccion,
                    cargo=cargo,
                    monto_abonado=monto_a_aplicar,
                    saldo_previo=saldo_previo,
                    saldo_restante=cargo.saldo_pendiente
                ))

                monto_restante -= monto_a_aplicar

                if cargo.saldo_pendiente <= 0:
                    cargo.estado = "pagado"
                elif cargo.saldo_pendiente < cargo.monto_total:
                    cargo.estado = "parcial"

                cargos_modificados.append(cargo)

            DetallePago.objects.bulk_create(detalle_pagos_nuevos)
            Cargo.objects.bulk_update(cargos_modificados, ["estado", "saldo_pendiente"])

            transaction.on_commit(partial(procesar_envio_comprobando_whatsapp.delay, transaccion.pk, esquema))
            for instalacion in cliente.instalaciones.filter(servicio_activo=False):
                transaction.on_commit(partial(verificar_y_reactivar_instalacion.delay, instalacion.pk, esquema))

        url_recibo = reverse("descargar_recibo_transaccion", args=[transaccion.pk])
        messages.success(
            request,
            format_html(
                'Pago de <b>{}</b> registrado. <a href="{}" target="_blank" class="font-semibold underline ml-2">Imprimir comprobante</a>',
                formato_moneda(monto_recibido),
                url_recibo,
            ),
        )
        return redirect(url_cliente)
