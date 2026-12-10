# Pruebas de la API REST — Ferretería (`TI3041 - ES4`)

Este documento registra las recomendaciones de seguridad aplicadas en la **Etapa 3**, los hallazgos corregidos durante la verificación y los resultados actualizados de la ejecución completa de pruebas de la **Etapa 4**.

- **Fecha de última verificación:** `2026-12-10`
- **Colección importable (Postman / VS Code / Thunder Client):** `coleccion_api_postman.json` (esquema v2.1.0 validado)
- **Pruebas automatizadas DRF:** `ferreteria/tests.py` (`python manage.py test ferreteria -v 2` → `9/9 OK` en `8.957s`)
- **Anexo de uso de IA:** `anexo_uso_ia.md`
- **Base URL local:** `http://127.0.0.1:8000`

---

## 1. Endpoints implementados

| Método | Ruta | Acceso | Descripción |
| --- | --- | --- | --- |
| `GET` | `/api/productos/` | Público | Listado completo de productos |
| `GET` | `/api/productos/<id>/` | Público | Detalle de un producto (`200` o `404`) |
| `POST` | `/api/productos/` | JWT requerido | Crear producto (`201` válido / `400` inválido / `401` sin token) |
| `PUT` | `/api/productos/<id>/` | JWT requerido | Actualización completa de producto (`200` / `400` / `401` / `404`) |
| `PATCH` | `/api/productos/<id>/` | JWT requerido | Actualización parcial de producto (`200` / `400` / `401` / `404`) |
| `DELETE` | `/api/productos/<id>/` | JWT requerido | Eliminación de producto (`204` / `401` / `404`) |
| `POST` | `/api/token/` | Público (credenciales) | Emisión de par de tokens JWT (`access` y `refresh`) |
| `POST` | `/api/token/refresh/` | Público (refresh token) | Refresco de `access` con rotación y blacklist del `refresh` anterior |
| `POST` | `/api/token/verify/` | Público (token) | Verificación de validez de un token JWT |

---

## 2. Recomendaciones de seguridad aplicadas (Etapa 3)

Validadas contra la documentación oficial de [Django REST Framework](https://www.django-rest-framework.org/) y [Simple JWT](https://django-rest-framework-simplejwt.readthedocs.io/):

1. **Expiración, rotación y blacklist de tokens (`SIMPLE_JWT`):**
   - `ACCESS_TOKEN_LIFETIME = timedelta(minutes=15)`: ventana de vida corta para limitar el impacto ante una filtración del token de acceso.
   - `REFRESH_TOKEN_LIFETIME = timedelta(days=1)`: evita sesiones indefinidas.
   - `ROTATE_REFRESH_TOKENS = True` y `BLACKLIST_AFTER_ROTATION = True` (con `rest_framework_simplejwt.token_blacklist` en `INSTALLED_APPS` y migrado): cada llamada a `/api/token/refresh/` emite un nuevo `refresh` e invalida inmediatamente el anterior (`401` si se intenta reutilizar).
   - `UPDATE_LAST_LOGIN = True`, `ALGORITHM = 'HS256'`, `AUTH_HEADER_TYPES = ('Bearer',)`.
2. **Permisos por método (`REST_FRAMEWORK` + vistas):**
   - `DEFAULT_AUTHENTICATION_CLASSES` utiliza exclusivamente `JWTAuthentication`, lo que garantiza **`401 Unauthorized`** (con encabezado `WWW-Authenticate: Bearer`) ante solicitudes de escritura sin token válido.
   - `DEFAULT_PERMISSION_CLASSES` y `permission_classes` en las vistas utilizan `IsAuthenticatedOrReadOnly`: los métodos seguros (`GET`, `HEAD`, `OPTIONS`) permanecen públicos y los de escritura (`POST`, `PUT`, `PATCH`, `DELETE`) requieren JWT válido.
3. **Manejo de errores y protección contra abuso:**
   - Manejador personalizado `ferreteria.api_exceptions.custom_exception_handler`: estandariza las respuestas de error en JSON incluyendo `status_code` sin filtrar trazas internas.
   - Throttling oficial (`AnonRateThrottle`: `100/minute`, `UserRateThrottle`: `200/minute`) para mitigar fuerza bruta sobre `/api/token/` y abuso de endpoints.
4. **Recomendaciones adicionales para producción:**
   - Mover `SECRET_KEY` a variable de entorno, establecer `DEBUG = False`, restringir `ALLOWED_HOSTS`, exigir HTTPS y, si solo administradores debieran editar el catálogo, restringir escritura con `request.user.is_staff`.

---

## 3. Hallazgos y correcciones realizadas durante las pruebas

1. **Error en `INSTALLED_APPS` (`config/settings.py`, heredado de Etapa 0):** contenía `'djangorestframework'` y `'djangorestframework_simplejwt'`, lo cual generaba `ModuleNotFoundError`. Se corrigió según documentación oficial a `'rest_framework'`, `'rest_framework_simplejwt'` y `'rest_framework_simplejwt.token_blacklist'`.
2. **Tablas de blacklist pendientes:** se ejecutó `python manage.py migrate` para aplicar las migraciones de `token_blacklist` requeridas por `BLACKLIST_AFTER_ROTATION = True`.
3. **Error al importar `coleccion_api_postman.json` en la extensión de Postman de VS Code (`Could not import collection. Please try again.`):** el validador estricto del esquema Postman v2.1.0 rechazaba un `_postman_id` no hexadecimal y las URLs como cadena simple. Se corrigió el archivo con un UUIDv4 válido, objetos `url` estructurados (`raw`, `host`, `path`), `options.raw.language: "json"`, `type: "string"` en variables y `response: []`, logrando la importación exitosa.

---

## 4. Registro actualizado de ejecución de pruebas (`2026-12-10`)

### 4.1 Tabla resumen — Código esperado vs. obtenido

| # | Caso de prueba | Método y Endpoint | Código esperado | Código obtenido | Resultado | Observaciones |
| --- | --- | --- | :---: | :---: | :---: | --- |
| 01 | Listado completo de productos (público) | `GET /api/productos/` | `200` | `200` | **OK** | Devuelve arreglo JSON con los 41 productos poblados en BD |
| 02 | Detalle de producto existente (público) | `GET /api/productos/1/` | `200` | `200` | **OK** | Devuelve `"Martillo de Uña 16oz"` con `categoria_nombre` |
| 03 | Detalle de producto inexistente | `GET /api/productos/99999/` | `404` | `404` | **OK** | Respuesta JSON estandarizada (`status_code: 404`) |
| 04 | Escritura `POST` sin token | `POST /api/productos/` | `401` | `401` | **OK** | Rechazado por falta de credenciales JWT |
| 05 | Escritura `DELETE` sin token | `DELETE /api/productos/1/` | `401` | `401` | **OK** | Rechazado por falta de credenciales JWT |
| 06 | Obtener token JWT (superusuario) | `POST /api/token/` | `200` | `200` | **OK** | Devuelve par válido `access` y `refresh` |
| 07 | Refrescar token JWT (con rotación) | `POST /api/token/refresh/` | `200` | `200` | **OK** | Emite nuevo `access` y nuevo `refresh` rotado |
| 08 | Reutilizar refresh token rotado (blacklist) | `POST /api/token/refresh/` | `401` | `401` | **OK** | Respuesta: `"Token está en la blacklist"` |
| 09 | Crear producto válido (con JWT) | `POST /api/productos/` | `201` | `201` | **OK** | Crea producto `"Llave de Torque 1/2 Pulgada"` (`id: 43`) |
| 10 | Crear producto inválido (con JWT) | `POST /api/productos/` | `400` | `400` | **OK** | Rechaza nombre corto, stock negativo, precio `<= 0` y categoría inexistente |
| 11 | Actualizar producto parcial (`PATCH` con JWT) | `PATCH /api/productos/43/` | `200` | `200` | **OK** | Actualiza `stock` a `25` y `precio` a `36990.00` |
| 12 | Actualizar producto completo (`PUT` con JWT) | `PUT /api/productos/43/` | `200` | `200` | **OK** | Actualiza nombre, stock, precio, categoría e imagen |
| 13 | Eliminar producto (`DELETE` con JWT) | `DELETE /api/productos/43/` | `204` | `204` | **OK** | Elimina el recurso sin cuerpo de respuesta |
| 14 | Verificar producto eliminado | `GET /api/productos/43/` | `404` | `404` | **OK** | Confirma que el producto ya no existe en la BD |

**Resumen de ejecución actual:**
- **Colección API:** `14 / 14` casos aprobados (`100%`).
- **Suite automatizada (`python manage.py test ferreteria -v 2`):** `9 / 9` tests aprobados (`OK`, `8.957s`).
- **Chequeo de integridad (`python manage.py check`):** `0` errores / advertencias.

---

### 4.2 Evidencia de respuestas JSON obtenidas

- **Caso 04 (`POST /api/productos/` sin token → `401`):**
```json
{
  "status_code": 401,
  "detail": "Las credenciales de autenticación no se proveyeron."
}
```

- **Caso 08 (`POST /api/token/refresh/` con refresh token rotado → `401`):**
```json
{
  "status_code": 401,
  "detail": "Token está en la blacklist",
  "code": "token_not_valid"
}
```

- **Caso 10 (`POST /api/productos/` con datos inválidos → `400`):**
```json
{
  "status_code": 400,
  "nombre": ["El nombre del producto debe tener al menos 3 caracteres."],
  "stock": ["Asegúrese de que este valor es mayor o igual a 0."],
  "precio": ["El precio debe ser mayor a 0."],
  "categoria": ["Clave primaria \"9999\" inválida - objeto no existe."]
}
```

---

## 5. Reproducción manual (`curl` y Postman)

Con el servidor corriendo (`python manage.py runserver`):

```bash
# 01. Listado público (200)
curl -i http://127.0.0.1:8000/api/productos/

# 02. Detalle existente (200)
curl -i http://127.0.0.1:8000/api/productos/1/

# 03. Detalle inexistente (404)
curl -i http://127.0.0.1:8000/api/productos/99999/

# 04. Escritura sin token (401)
curl -i -X POST http://127.0.0.1:8000/api/productos/ \
  -H "Content-Type: application/json" \
  -d '{"nombre":"Sin Token","stock":5,"precio":"9990.00","categoria":1}'

# 06. Obtener token JWT con superusuario (200)
curl -i -X POST http://127.0.0.1:8000/api/token/ \
  -H "Content-Type: application/json" \
  -d '{"username":"juaco","password":"TU_PASSWORD"}'

# 07. Refrescar token JWT (200)
curl -i -X POST http://127.0.0.1:8000/api/token/refresh/ \
  -H "Content-Type: application/json" \
  -d '{"refresh":"TU_REFRESH_TOKEN"}'

# 09. Crear producto válido con JWT (201)
curl -i -X POST http://127.0.0.1:8000/api/productos/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer TU_ACCESS_TOKEN" \
  -d '{"nombre":"Llave de Torque 1/2 Pulgada","stock":15,"precio":"34990.00","categoria":1}'

# 10. Crear producto inválido con JWT (400)
curl -i -X POST http://127.0.0.1:8000/api/productos/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer TU_ACCESS_TOKEN" \
  -d '{"nombre":"Ab","stock":-3,"precio":"0.00","categoria":9999}'

# 11. Actualizar producto con PATCH (200)
curl -i -X PATCH http://127.0.0.1:8000/api/productos/43/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer TU_ACCESS_TOKEN" \
  -d '{"stock":25,"precio":"36990.00"}'

# 13. Eliminar producto con DELETE (204)
curl -i -X DELETE http://127.0.0.1:8000/api/productos/43/ \
  -H "Authorization: Bearer TU_ACCESS_TOKEN"
```

### Ejecución en Postman (VS Code o Escritorio)
1. Inicia el servidor: `python manage.py runserver`.
2. Importa `coleccion_api_postman.json`.
3. En la pestaña **Variables** de la colección, configura `username` (`juaco`) y `password` con la contraseña de tu superusuario y guarda (`Ctrl + S`).
4. Ejecuta las peticiones del `01` al `14` en orden (los scripts guardan automáticamente `access_token`, `refresh_token`, `old_refresh_token` y `producto_id`).