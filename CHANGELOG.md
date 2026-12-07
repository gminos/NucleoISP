# Registro de Cambios (Changelog)

Todas las novedades, cambios y correcciones del proyecto Administrador ISP serán documentadas en este archivo.

El formato está basado en [Keep a Changelog](https://keepachangelog.com/es-ES/1.0.0/), y este proyecto se adhiere a [Versionamiento Semántico (SemVer)](https://semver.org/lang/es/).

## [Unreleased]

## [4.1.0] - 2026-12-07

### Añadido
- **Caja rapida:** Busqueda por nombre o telefono (ya no por id interno). Si hay varias coincidencias se muestra una lista para elegir, en lugar de tomar la primera en silencio; si no hay ninguna, la tarjeta lo dice y sugiere como buscar.
- **Caja rapida:** Cada cargo pendiente indica si esta vencido ("N dias de atraso"), vence hoy o aun no vence, y la cabecera del cliente avisa si el servicio esta suspendido o se suspendera en la proxima ejecucion.
- **Pagina de suspension:** Muestra el nombre de la empresa, la marca NucleoISP y, si se configura `SOPORTE_CONTACTO`, el contacto de soporte.
- **Configuracion:** Variable `SOPORTE_CONTACTO` (opcional).

### Cambiado
- **Caja rapida:** Rehecha con las tarjetas, campos y botones de Unfold; hereda el modo oscuro y los colores del panel. El metodo de pago se elige con dos botones con icono, del mismo alto y borde que los campos, y la confirmacion usa un dialogo nativo (se cierra con Escape) con el monto y el cliente; "Volver" deja de ser un boton rojo.
- **Caja rapida:** Todo va en un solo contenedor con el estilo de los listados de Unfold: el buscador arriba, igual al de los listados (sin boton "Buscar", se envia con Enter y se enfoca con `/`), y los estados vacio y sin resultados con el mismo aspecto que "No se encontraron resultados". La cabecera del cliente muestra un avatar con sus iniciales y la vereda y el telefono solo con su icono. El estado de cada cargo va en la linea de la fecha de emision.
- **Caja rapida:** Cargos y cobro van en dos columnas iguales del mismo contenedor, separadas por una linea, en lugar de un recuadro aparte. El cobro muestra arriba "Total a pagar" con el valor grande debajo, el monto se escribe con los puntos de miles puestos solos y "Usar el total" aparece cuando el monto ya no es el total. Solo se avisa si el monto supera el total (campo en rojo); en un abono parcial, la confirmacion dice cuanto quedara pendiente.
- **Caja rapida:** El monto recibido es un entero sin centavos; el servidor acepta los puntos de miles y rechaza decimales.
- **Caja rapida:** La nota del formulario describe el orden real de abono (mensualidades, reconexion e instalacion, de la mas antigua a la mas reciente).
- **Panel de control:** "Pendientes de suspension", "Mayores deudores" y "Deuda por dias de atraso" pasan a la segunda fila, junto a los indicadores.
- **Interfaz:** Textos visibles del panel, la caja y el menu con tildes y solo la primera letra en mayuscula. El menu ya no muestra el titulo "Navegacion" sobre un unico enlace.
- **Enlaces a la caja:** Los enlaces de "Mayores deudores" abren la caja con `?cliente=<id>`.

### Corregido
- **Caja rapida:** El titulo de la pestaña decia siempre "Arint Conexiones"; ahora usa el nombre del inquilino.
- **Caja rapida:** El metodo de pago recibido se valida contra los metodos permitidos.
- **Caja rapida:** Un saldo con centavos ya no sugiere un monto redondeado hacia arriba que superaba la deuda.
- **Caja rapida:** Pulsar Enter en "Monto recibido" registraba el pago sin pasar por la confirmacion; ahora abre el mismo dialogo que el boton.
- **Caja rapida:** El registro del pago (transaccion, detalles y saldos) se guarda en una sola transaccion de base de datos: si algo falla, no queda un pago a medias. Los cargos del cliente se bloquean mientras se aplica el pago, para que dos cobros simultaneos no superen la deuda, y el envio del comprobante y la reactivacion del servicio se encolan solo despues de guardar.
- **Panel maestro:** "Vence en 1 dias" pasa a "Vence en 1 dia".

## [4.0.1] - 2026-11-26

### Corregido
- **Favicon:** Con el tema oscuro del navegador el favicon casi no se veia, porque el trazo de la "N" es casi negro. El nuevo `favicon.svg` usa `prefers-color-scheme` para cambiar a los colores de `logo-dark.svg` en oscuro; en claro se ve igual que antes. Si el inquilino tiene logo propio, se sigue usando ese archivo sin cambios (ver "Notas de operacion" en el `README.md`).

## [4.0.0] - 2026-11-22

Version mayor: actualizar un despliegue existente requiere intervencion manual (ver "Notas de migracion").

### Añadido
- **HTTPS en produccion:** Caddy termina el TLS con un certificado wildcard de Let's Encrypt para el dominio base y todos sus subdominios, obtenido y renovado automaticamente con el desafio DNS-01 a traves de la API de Cloudflare. Cada inquilino nuevo queda cubierto sin tocar Caddy ni el DNS. Las peticiones por HTTP se redirigen a HTTPS y se habilita HTTP/3.
- **Docker (imagen de Caddy):** `caddy/Dockerfile` compila Caddy 2.11.9 con el modulo `caddy-dns/cloudflare` v0.2.4 en una etapa aparte y copia solo el binario sobre `caddy:2.11.9-alpine` (imagen `nucleoisp-caddy:2.11.9-cloudflare`).
- **Configuracion:** Variables `DOMINIO_BASE`, `CF_API_TOKEN` y `ACME_EMAIL` para Caddy, y `SECURE_HSTS_SECONDS` (por defecto 3600) para Django.
- **Documentacion:** Seccion de despliegue en produccion en el `README.md`: requisitos de DNS y del token de Cloudflare, variables, arranque, inicializacion del inquilino publico y advertencias de `check --deploy` omitidas a proposito.

### Cambiado
- **Docker (proxy):** El servicio `nginx` se reemplaza por `caddy`, que publica los puertos 80 y 443 (TCP y UDP) y guarda certificados y configuracion en los volumenes `caddy_data` y `caddy_config`.
- **Django detras del proxy:** Con `DJANGO_DEBUG=false` se confia en `X-Forwarded-Proto` del proxy (`SECURE_PROXY_SSL_HEADER`), de modo que Django reconoce las peticiones HTTPS y la verificacion CSRF funciona en los subdominios de los inquilinos.

### Eliminado
- **Docker:** `nginx.conf` y el servicio `nginx`.
- **Configuracion:** Definiciones duplicadas de `USE_TZ` y `LOCALE_PATHS` en `conexiones/settings.py`.

### Seguridad
- **Django (produccion):** Las cookies de sesion y CSRF se marcan `Secure` y se envia HSTS con `includeSubDomains`. No se activan `SECURE_SSL_REDIRECT` (la redireccion la hace Caddy) ni `SECURE_HSTS_PRELOAD`.
- **Caddy:** Recibe solo `CF_API_TOKEN`, `DOMINIO_BASE` y `ACME_EMAIL`, no el archivo de entorno completo; el token se lee en tiempo de ejecucion y no queda escrito en la configuracion cargada. Los volumenes de estaticos y media se montan en solo lectura.

### Notas de migracion
- Requisitos: dominio con el DNS en Cloudflare, registros `A` para el dominio base y para `*` en modo "Solo DNS" y un token de API con permisos Zona: Leer y DNS: Editar limitado a la zona. Los puertos 80 y 443 del servidor deben quedar libres para Caddy.
- Agregar al `.env` `DOMINIO_BASE`, `CF_API_TOKEN` y `ACME_EMAIL`; sin ellas `docker compose` no arranca. Agregar el dominio a `DJANGO_ALLOWED_HOSTS` con un punto al inicio (`.tudominio.com`).
- Eliminar el contenedor de nginx de la version anterior: `docker compose down --remove-orphans` y luego `docker compose up -d --build`.
- El inquilino publico debe tener el dominio base como dominio principal, y cada inquilino existente su subdominio `slug.tudominio.com`. En una instalacion que use `localhost`, agregar los dominios nuevos como principales; los anteriores quedan como secundarios.
- Despues de cambiar el `.env`, recrear los servicios (`docker compose up -d --force-recreate`): `restart` no vuelve a leer las variables.

## [3.1.1] - 2026-11-15

### Corregido
- **Panel de control:** Las tarjetas "Cobrado este mes" y "Servicios activos" se desarmaban cuando mostraban la variacion frente al mes anterior: la etiqueta heredaba el enlace de la tarjeta y quedaba un enlace dentro de otro.

## [3.1.0] - 2026-11-15

### Añadido
- **Panel de control (inquilino):** Indicadores del mes en curso: cobrado (con variacion frente al mismo tramo de dias del mes anterior y reparto por metodo de pago), cartera por cobrar con monto vencido, servicios activos con altas del mes, suspendidos e ingreso mensual esperado, y porcentaje recaudado de lo facturado en el mes.
- **Panel de control (inquilino):** Grafica de facturado vs. cobrado de los ultimos 12 meses, deuda por dias de atraso (aun no vence, 1-30, 31-60, 61-90 y mas de 90 dias), mayores deudores con enlace a caja rapida, servicios con mensualidad vencida pendientes de suspension y uso del paquete contratado (clientes y routers).
- **Panel de control (maestro):** Empresas por estado de cuenta, ingreso mensual esperado de paquetes y routers extra, empresas con pago vencido o por vencer en 7 dias y uso del limite de clientes por empresa.
- **Pruebas:** Pruebas unitarias de las funciones auxiliares del panel (`base/tests.py`).

### Cambiado
- **Panel de control:** Se redisena con los componentes de Unfold (graficas, titulos y etiquetas), usando el Chart.js incluido en Unfold en lugar del CDN sin version fija. Las tarjetas y barras de progreso son plantillas propias con la misma estructura que las de Unfold, pero con un fondo que contrasta con la pagina en modo oscuro. Las graficas siguen el color primario.
- **Panel de control:** Las distribuciones por plan y por vereda se muestran como barras ordenadas (las veredas fuera de las 8 principales se agrupan en "Otras") en lugar de graficas de torta.
- **Panel de control:** Los montos usan el formato de la plataforma (`$ 1.250.000`).
- **Refactorizacion:** El calculo de metricas se movio de `base/views.py` al paquete `base/dashboard/` y la plantilla se dividio en `templates/admin/dashboard/inquilino.html` y `maestro.html`.

### Eliminado
- **Panel de control:** Objetivo fijo de 100 servicios, que era igual para todos los inquilinos (reemplazado por el uso del paquete contratado), y los totales historicos de pagos e instalaciones.

### Corregido
- **Panel de control:** Los meses sin movimientos aparecen en cero en las graficas en lugar de desaparecer del eje.
- **Panel de control:** Los nombres de los meses se muestran en español; antes dependian del locale del sistema.
- **Panel de control:** "Instalaciones en año actual" contaba solo servicios activos, a diferencia de su ingreso asociado.
- **Panel de control:** Las graficas no tenian altura y algunos colores no se aplicaban, porque usaban clases que no existen en la hoja de estilos de Unfold (`h-64`, `text-green-600`).

## [3.0.0] - 2026-11-14

Version mayor: actualizar un despliegue existente requiere intervencion manual (ver "Notas de migracion").

### Añadido
- **Docker (servicio `migrate`):** Nuevo servicio de una sola ejecucion que aplica `migrate_schemas --shared` y `--tenant` (y en produccion `collectstatic`). `web`, `celery_worker` y `celery_beat` esperan a que termine con exito.
- **Docker (healthchecks):** `db` (`pg_isready`) y `redis` (`redis-cli ping`) tienen healthcheck; los servicios dependientes arrancan solo cuando estan sanos.
- **Docker (logs):** Rotacion de logs `json-file` en todos los contenedores (3 archivos de 10 MB como maximo).
- **Configuracion:** Variables `WEB_CONCURRENCY` (workers de gunicorn, por defecto 3) y `CELERY_WORKER_CONCURRENCY` (procesos del worker, por defecto 2), en lugar de derivarlos de la cantidad de CPU.
- **Documentacion:** `CELERY_WORKER_CONCURRENCY` en la plantilla `.env.dev` del `README.md` y uso de `up -d --build -V` cuando cambian las dependencias.

### Cambiado
- **Docker (imagen):** Imagen base `python:3.13-slim-trixie` con `uv` 0.13.8 copiado desde su imagen oficial. Dependencias instaladas con `uv sync --locked`, bytecode precompilado y paquetes del sistema sin recomendados.
- **Docker (imagen unica):** `web`, `celery_worker`, `celery_beat` y `migrate` comparten una sola imagen (`nucleoisp:latest` en produccion, `nucleoisp:dev` en desarrollo) en vez de construir una por servicio.
- **Docker (nombres):** Los contenedores pasan del prefijo `conexiones_` a `nucleoisp_`.
- **Docker (comandos):** Los procesos se ejecutan directamente desde el entorno virtual, sin `uv run` (por ejemplo `python manage.py ...`).
- **Docker (versiones):** `postgres:17.5` pasa a `postgres:17` (recibe parches de la 17 sin cambiar de version mayor), `nginx:alpine` se fija en `nginx:1.30-alpine` y `wg-easy` en la version 14.
- **Celery beat:** El archivo de programacion se guarda en `/tmp/celerybeat-schedule`; se pierde al reiniciar el contenedor, lo cual no afecta a las tareas `crontab`.
- **Docker (`.dockerignore`):** Depurado; ahora excluye tambien `.env.*`, `CHANGELOG.md`, `media/`, `staticfiles/` y `celerybeat-schedule*`.
- **Identidad visual:** Se rediseno el logotipo de NucleoISP (una "N" de red entre dos nodos, en la paleta verde del panel) y se agrego una variante para fondo oscuro (`logo-dark.svg`). El panel de administracion muestra la variante oscura en modo oscuro y el `README.md` elige el logotipo segun el tema claro u oscuro.
- **Refactorizacion:** Se extrajo la funcion auxiliar `_resolver_logo` en `conexiones/settings.py` para no duplicar la logica que decide entre el logo del inquilino y el logo por defecto.

### Eliminado
- **Docker:** `entrypoint.sh`, la variable `RUN_MIGRATIONS` y la dependencia de `netcat` (reemplazados por el servicio `migrate` y los healthchecks).
- **Docker:** Volumen `uv-cache` y variables de postgres duplicadas en `docker-compose.dev.yml`.

### Corregido
- **Docker (produccion):** Se eliminaron los bind mounts del codigo; el contenedor ejecuta el codigo incluido en la imagen.
- **Docker (produccion):** La imagen instala solo dependencias de produccion (sin `django-debug-toolbar`). Por ello no debe ejecutarse con `DJANGO_DEBUG=true`.

### Seguridad
- **Docker:** Los contenedores se ejecutan con el usuario sin privilegios `app` (UID/GID 1000, configurables con los argumentos de build `APP_UID` y `APP_GID`).
- **Docker:** En desarrollo, los puertos de web, postgres, redis y la interfaz de wg-easy solo escuchan en `127.0.0.1`.

### Notas de migracion
- Reconstruir la imagen: `docker compose up -d --build`. Los contenedores con nombre `conexiones_*` deben eliminarse (`docker compose down` con la version anterior) y actualizar cualquier script que use esos nombres.
- Los volumenes `media_data` y `static_data` creados por la version anterior pertenecen a root; ajustar el propietario antes de arrancar, por ejemplo: `docker run --rm -v <proyecto>_media_data:/data alpine chown -R 1000:1000 /data` (igual con `static_data`).
- Quitar `RUN_MIGRATIONS` del `.env`; las migraciones las ejecuta el servicio `migrate` en cada arranque.
- Reemplazar `uv run python manage.py` por `python manage.py` en los comandos `docker compose exec`.

## [2.4.0] - 2026-11-13

### Añadido
- **Facturacion (modo simulacion):** Nueva variable `WHATSAPP_SIMULATION_MODE` que, con `DJANGO_DEBUG=true`, desvia el envio de facturas por WhatsApp hacia el disco local (`media/simulaciones_facturas/`). Se ejecuta el flujo grafico completo (plantilla, PDF y conversion a imagen) y solo se omite la llamada a la API de Meta, lo que permite inspeccionar las imagenes y medir el consumo de recursos sin credenciales ni costos. Con la depuracion desactivada la simulacion no puede activarse.
- **Comando `crear_datos_simulacion`:** Genera en lote clientes, instalaciones y facturas pendientes de prueba en un esquema (`--schema` obligatorio, `--cantidad` opcional). Reemplaza los datos de simulacion previos dentro de una unica transaccion y solo puede ejecutarse con `DJANGO_DEBUG=true`.
- **Comando `purgar_facturas_simuladas`:** Elimina las imagenes generadas en modo simulacion. Solo puede ejecutarse con `DJANGO_DEBUG=true`.
- **Tarea `procesar_envio_facturas`:** Nuevo parametro opcional `schema_name` para procesar un unico inquilino. En modo simulacion es obligatorio, evitando simular sin querer los envios de todos los inquilinos.
- **Documentacion:** Se agrego `WHATSAPP_SIMULATION_MODE` a la plantilla `.env.dev` del `README.md`.

### Cambiado
- **Facturacion:** La validacion de credenciales de WhatsApp del inquilino se ejecuta antes de generar el PDF, evitando renderizar facturas que no se podran enviar.
- **Refactorizacion:** Se reemplazo `print()` por un logger de modulo en `facturacion/services/whatsapp.py`, con niveles segun gravedad e identificador de factura en los mensajes. Se extrajeron las funciones auxiliares `_formatear_telefono` y `_pdf_a_jpeg_bytes`, compartidas por el envio de facturas y de comprobantes.
- **Refactorizacion:** Se reorganizaron las importaciones de `crear_datos_simulacion.py` adoptando el estilo de "piramide invertida" (orden descendente por longitud).

## [2.3.8] - 2026-09-02

### Arreglado
- **Documentación y Seguridad:** Se actualizó el bloque de WireGuard en el `README.md` reemplazando la variable obsoleta `WG_PASSWORD` por las variables `WG_EASY_API_PASSWORD` (en texto plano para Django) y `PASSWORD_HASH` (hash bcrypt para `wg-easy`), garantizando que la autenticación de la API de VPN funcione de extremo a extremo sin errores de autorización. Se sincronizó también el archivo `.env.dev`.

## [2.3.7] - 2026-08-20

### Arreglado
- **Documentación:** Se corrigieron las variables de entorno en la plantilla de ejemplo `.env.dev` del `README.md` (`DJANGO_DEBUG=true` en lugar de `DEBUG=True`, y `DJANGO_ALLOWED_HOSTS=.localhost,127.0.0.1` en lugar de `.nucleoisp.localhost`) para evitar errores de conexión HTTP 400 (`DisallowedHost`) y asegurar que Django inicie con la depuración activa en desarrollo. Se añadió también `POSTGRES_PORT=5432`.

## [2.3.6] - 2026-07-24

### Arreglado
- **Documentación:** Se actualizaron las instrucciones de inicio y despliegue local en el `README.md` para utilizar explícitamente el archivo `docker-compose.dev.yml` en modo desarrollo y corregir la secuencia numerada de pasos.

## [2.3.5] - 2026-07-08

### Arreglado
- **Redes (VPN):** Se reemplazó el uso de `print()` por el módulo estándar de `logging` en `redes/admin.py` para evitar fugas de información técnica (Tracebacks) hacia el cliente final cuando falla la conexión con el contenedor `wg-easy`.
- **Experiencia de Usuario:** Se mejoraron los mensajes de alerta de fallo de VPN para que sean limpios, profesionales e incluyan códigos de error de soporte (`ERR-VPN-01`, `ERR-VPN-02`).

### Cambiado
- **Refactorización:** Se eliminó la validación condicional de desarrollo que inyectaba el texto "TU_IP_PUBLICA_O_DDNS" en los scripts de WireGuard. Ahora el generador confía exclusivamente en el dominio dinámico del `Host` HTTP (`request.get_host()`), lo que mejora la limpieza del código y soporta nativamente túneles como Ngrok sin necesidad de variables de entorno.
- **Refactorización:** Se reorganizaron las importaciones de dependencias en `redes/admin.py` adoptando el estilo visual de "pirámide invertida" (orden descendente por longitud) y se eliminaron las importaciones en línea (`inline imports`).

## [2.3.4] - 2026-07-06

### Arreglado
- **Multitenencia:** Se eliminó el dominio base estático (`localhost`) al crear nuevas empresas (inquilinos). Ahora el dominio se hereda dinámicamente consultando el dominio primario del esquema público, garantizando el funcionamiento transparente en entornos de producción y desarrollo.
- **Documentación:** Se corrigió el dominio público de desarrollo en el `README.md` (`nucleoisp.localhost` -> `localhost`) siguiendo las convenciones estándar.

### Cambiado
- **Refactorización:** Se reorganizaron las importaciones de dependencias en `nucleo_admin/admin.py` adoptando el estilo visual de "pirámide invertida" (orden descendente por longitud) y se eliminaron las importaciones en línea (`inline imports`) para mejorar la legibilidad y las buenas prácticas.

## [2.3.3] - 2026-07-01

### Arreglado
- **Infraestructura (Docker):** Se solucionó una condición de carrera (race condition) en el arranque de la base de datos PostgreSQL que causaba que los contenedores de Celery (Worker y Beat) colapsaran (`DuplicateTable`). Ahora, las migraciones de Django se ejecutan exclusivamente en el contenedor `web` mediante la variable condicional `RUN_MIGRATIONS=true` en los archivos `docker-compose.yml` y `docker-compose.dev.yml`.

## [2.3.2] - 2026-07-01

### Arreglado
- **Facturación y Contabilidad:** Se cambió la regla de borrado en cascada (`models.CASCADE`) por protección estricta (`models.PROTECT`) en las relaciones de `Factura`, `Cargo` y `Transaccion` hacia los modelos de `Instalacion` y `Cliente`. Esto impide la eliminación accidental de historiales financieros y transacciones huérfanas al borrar una instalación o cliente del sistema.

## [2.3.1] - 2026-07-01

### Arreglado
- **Instalaciones:** Se eliminó la propiedad `null=True` del campo `router` en la base de datos y se aplicó protección en cascada (`on_delete=models.PROTECT`). Esto obliga a que toda instalación tenga un router asignado para garantizar la creación automática de usuarios PPPoE y evita borrar routers que tengan instalaciones activas.

## [2.3.0] - 2026-07-01

### Añadido
- **Panel de Administración (Routers):** Se integró una nueva acción personalizada ("Mikrotik: Ver usuarios conectados") que permite consultar en tiempo real el listado y la cantidad de sesiones activas directamente desde la API de Mikrotik (`/ppp/active`).
- **Lógica de Red (Mikrotik):** Se implementó la función `obtener_conectados` en el core de interacción con Mikrotik (`redes/mikrotik_cliente.py`).
- **Infraestructura:** Se añadió el mapeo del volumen `./redes:/app/redes` en el archivo `docker-compose.yml` para los servicios `web` y `celery`, garantizando la correcta sincronización de código en el entorno de producción.

## [2.2.1] - 2026-07-01

### Cambiado
- **Interfaz (Facturas PDF):** Se optimizó la hoja de estilos (CSS) de la plantilla de facturación (`factura_pdf.html`). Se ajustaron los márgenes (`1.5cm`), tipografía (`11pt`) y espaciados internos a un "punto medio" para evitar que facturas con 2 cargos generen un desbordamiento hacia una segunda página sin perder el diseño premium.
- **Nomenclatura Contable:** Se renombró la cabecera de la tabla de cargos de "Subtotal" a "Total" para eliminar la redundancia cognitiva con la fila inferior.
- **Diseño Responsivo (Nombres Largos):** Se forzó un salto de línea (`<br>`) debajo de la etiqueta "Facturado a:" para asegurar que los nombres de clientes inusualmente largos tengan el ancho total de la columna, evitando cortes asimétricos o desalineaciones visuales en la tabla.

## [2.2.0] - 2026-06-30

### Añadido
- **WhatsApp API (Multipage PDF):** Se implementó una lógica de concatenación vertical usando la librería `Pillow` en el servicio de WhatsApp. Esto asegura que si una factura o comprobante de pago abarca múltiples páginas, todas las hojas se fusionarán en una sola imagen (tipo pergamino) de manera transparente, evitando descartar datos de los cargos de los clientes.

## [2.1.9] - 2026-06-30

### Corregido
- **Base de Datos (Migraciones):** Se aplicaron y generaron las migraciones correspondientes a la base de datos para reflejar el cambio estructural de los campos `DateField` (de `timezone.now` a `timezone.localdate`). Esto asegura que la integridad de esquema concuerde con el código fuente.
- **Zonas Horarias (Facturación):** Se reparó el desfase de horas UTC en transacciones y facturas.

## [2.1.8] - 2026-06-30

### Cambiado
- **Correos Electrónicos (UX/UI):** Se actualizó la paleta de colores de la plantilla HTML `bienvenida_isp.html` para coincidir con la identidad corporativa de NucleoISP (azul/índigo profundo `#4f46e5`). Se removió la firma genérica duplicada.
- **Correos Electrónicos (Fix):** Se implementó un identificador invisible dinámico (`timestamp` UNIX) al final de los correos del sistema para evitar que clientes como Gmail colapsen el pie de página bajo la etiqueta de "Contenido recortado" (`[...]`) en hilos de correos múltiples.

## [2.1.7] - 2026-06-30

### Corregido
- **Seguridad / Rendimiento (Debug Toolbar):** Se solucionó una fuga de información y rendimiento en producción donde el panel `django-debug-toolbar` se inyectaba en las páginas incluso si `DJANGO_DEBUG` estaba en `false`. El módulo se removió de las listas quemadas (`TENANT_APPS` y `MIDDLEWARE`) y ahora se carga dinámicamente solo si `DEBUG` es verdadero.

## [2.1.6] - 2026-06-30

### Cambiado
- **Documentación (README):** Se eliminó el paso manual redundante de ejecutar `migrate_schemas --shared` de la guía de despliegue inicial, ya que esta acción ahora está automatizada en el script de arranque de Docker (`entrypoint.sh`).

## [2.1.5] - 2026-06-30

### Corregido
- **Entrypoint de Docker (Migraciones):** Se parcheó un bug crítico en `entrypoint.sh` donde las migraciones no se estaban ejecutando al inicializar los contenedores. Se agregaron los comandos obligatorios de `django-tenants` (`migrate_schemas --shared` y `migrate_schemas --tenant`) para asegurar que cualquier base de datos en blanco despliegue todas las tablas automáticamente antes de iniciar Gunicorn, evitando el error 500 "relation does not exist".

## [2.1.4] - 2026-06-30

### Corregido
- **Infraestructura Nginx/Docker:** Se corrigió un error crítico arquitectónico en el proxy inverso y en la orquestación de Docker que impedía la persistencia y carga de archivos subidos por el usuario (logos de inquilinos). Se creó el volumen `media_data` en Docker Compose y se mapeó a la ruta `/media/` en `nginx.conf`.
- **Seguridad Web:** Se añadieron cabeceras X-Forwarded-Proto al Proxy Inverso para proteger contra ataques CSRF y permitir que Django construya URIs absolutas correctas detrás de una terminación SSL (HTTPS). Adicionalmente, se configuraron cabeceras HTTP Upgrade para soporte de WebSockets y timeouts optimizados.

## [2.1.3] - 2026-06-30

### Cambiado
- **UX/UI (Navegación):** Se reordenó el menú lateral del panel de administración (Django Unfold). La sección "Redes e Infraestructura" ahora aparece por encima de "Ajustes generales", siguiendo el principio de diseño de jerarquizar las operaciones core del modelo de negocio por sobre las configuraciones estáticas de un solo uso.

## [2.1.2] - 2026-06-30

### Cambiado
- **Documentación del Proyecto:** Reescritura completa del archivo `README.md` para reflejar la evolución arquitectónica del proyecto hacia una plataforma B2B SaaS Multi-Tenant. Se integró el logotipo oficial de NucleoISP, se estandarizó la terminología (ej. "multi-tenant", "secrets"), se agregó la mención de notificaciones por WhatsApp, y se actualizaron las instrucciones de despliegue local para incluir configuraciones de correo electrónico (`EMAIL_HOST`), la nueva estructura `.env.dev` y el aprovisionamiento de subdominios. Se eliminó la sección de infraestructura por ser redundante.

## [2.1.1] - 2026-06-30

### Cambiado
- **Refactorización de Importaciones:** Refactorización estética (chore) en los módulos de `tasks.py` y `signals.py` dentro de la aplicación de `redes`. Se movieron todas las importaciones locales e internas hacia la cabecera del archivo, y se aplicó una regla de ordenamiento estricta por longitud de caracteres (de mayor a menor) para asegurar un código más limpio y legible según los estándares del proyecto.

## [2.1.0] - 2026-06-29

### Agregado
- **Adoctrinamiento Automático de Routers:** Nuevo sistema de señales (`signals.py`) en la aplicación de redes que detecta cuando un ISP registra un nuevo enrutador Mikrotik. Al ser detectado, se dispara una tarea asíncrona en Celery que busca todos los planes existentes en la base de datos del inquilino y los inyecta automáticamente en el nuevo equipo, eliminando la necesidad de sincronización manual y mejorando la experiencia de onboarding (UX).

## [2.0.1] - 2026-06-29

### Corregido
- **Caché y Assets Estáticos:** Implementado nuevo logotipo vectorial (`.svg`) de fondo transparente con branding oficial de NucleoISP. Se forzó la invalidación del caché estático cambiando las referencias en `settings.py` para asegurar que el cambio se refleje instantáneamente en las interfaces en la nube.

## [2.0.0] - 2026-06-29

Esta versión marca la evolución del proyecto de un Gestor ISP individual a una Plataforma SaaS B2B Multi-Inquilino. Ahora el sistema es capaz de alojar y gestionar a múltiples ISPs simultáneamente con aislamiento de bases de datos, control financiero y automatización de clientes.

### Agregado
- **Facturación SaaS B2B:** Nuevo modelo de gestión financiera para inquilinos (EmpresaISP) que incluye campos de estado de cuenta, fecha de próximo pago y días de gracia.
- **Middleware "Kill Switch":** Sistema de seguridad y proxy reverso que bloquea automáticamente a los ISPs morosos, redirigiendo su tráfico a una pantalla de "Servicio Suspendido".
- **Onboarding Automatizado:** Envío automático de credenciales (usuario y contraseña temporal) por correo electrónico al registrar un nuevo ISP, garantizando el principio de "Cero Confianza" (Zero Trust).
- **App Usuarios:** Nueva aplicación dedicada para la gestión del modelo de usuarios base (`usuarios`).

### Modificado
- **Arquitectura Multi-tenant:** Refactorización masiva de bases de datos utilizando esquemas de PostgreSQL (`django-tenants`), rompiendo la compatibilidad con el esquema público original de la v1.0.0 para lograr aislamiento de datos por ISP.
- **Estructura de Señales (Signals):** Implementación de archivos `signals.py` separados para las apps de facturación, instalaciones y planes para desacoplar la lógica de negocio.
- **Dependencias Docker:** Actualización de `pyproject.toml` y `docker-compose.yml` para reflejar el uso del gestor de paquetes `uv`.

### Corregido
- **Filtro Celery WhatsApp:** Solucionado error en el modelo de consultas asíncronas de facturación, asegurando que los recibos solo se generen para facturas en mora o estado parcial.

## [1.0.0] - 2026-06-21

Esta es la primera versión oficial estable ("Lanzamiento Inicial"). Convierte el proyecto de una prueba de concepto en un software completo de gestión para Proveedores de Servicios de Internet (ISP), incorporando control total sobre la red y automatización de cobros.

### Agregado (Nuevas Funciones)
- **Integración Mikrotik:** Comunicación bidireccional con equipos RouterOS mediante la API (Puerto 8728).
- **Control de Red:** Posibilidad de verificar usuarios conectados (Active Sessions) directamente desde el panel de instalaciones.
- **Botones de Acción (Admin):** Botones manuales en el panel para Suspender y Reactivar clientes de forma instantánea.
- **Corte Automático (Celery):** Sistema en segundo plano (Celery Beat) programado diariamente a las 00:01 AM para identificar y desconectar a los clientes morosos.
- **Reactivación Inmediata:** Restauración automática de la conexión del cliente al momento de registrar un pago en caja.
- **Inteligencia de Facturación:** El sistema de "Caja Rápida" ahora distribuye los pagos aplicando un peso jerárquico que prioriza las mensualidades sobre los cobros de instalación.
- **Notificaciones WhatsApp:** Generación de recibos PDF y envío automático por WhatsApp utilizando PyWa.

### Modificado
- El archivo `README.md` fue reescrito para eliminar detalles de proyectos anteriores y reflejar la naturaleza real de este sistema como un producto ISP.
- Refactorización de las vistas y modelos de la aplicación `facturacion` para soportar las tareas automáticas en segundo plano.

### Corregido
- Solucionado error visual (formato `NoneType`) al intentar eliminar instalaciones que provocaba la caída del panel.
- Solucionado error donde los pagos en caja absorbían el dinero a favor de las instalaciones viejas en lugar de las mensualidades activas.
