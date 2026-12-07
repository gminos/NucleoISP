from django.utils.deprecation import MiddlewareMixin
from django.shortcuts import render
from django.conf import settings

class TenantSuspensionMiddleware(MiddlewareMixin):
    def process_request(self, request):
        if hasattr(request, 'tenant'):
            tenant = request.tenant
            if tenant.schema_name != 'public' and tenant.estado_cuenta == 'suspendida':
                contexto = {"empresa": tenant.name, "contacto": settings.SOPORTE_CONTACTO}
                return render(request, 'nucleo_admin/suspendido.html', contexto, status=403)
