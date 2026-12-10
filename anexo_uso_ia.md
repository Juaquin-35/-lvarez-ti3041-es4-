# Anexo de Uso de Inteligencia Artificial — TI3041 ES4

Este anexo documenta de forma transparente todos los prompts utilizados durante el desarrollo, pruebas y depuración de la API REST del proyecto **Ferretería** (Django REST Framework + SimpleJWT), detallando el objetivo de cada consulta, su utilidad técnica y las validaciones/correcciones aplicadas.

---

## 1. Herramienta y alcance de uso

- **Asistente utilizado:** Antigravity (agente de asistencia para desarrollo de software).
- **Rol de la IA:** Apoyo en diagnóstico de configuración, implementación incremental por etapas (Etapas 1 a 4), recomendaciones de seguridad validadas contra documentación oficial, generación de colección de pruebas (Postman / `curl` / `APITestCase`) y depuración de errores reales durante las pruebas.
- **Validación humana y técnica:** Todo el código y las recomendaciones generadas fueron contrastadas con la documentación oficial de [Django REST Framework](https://www.django-rest-framework.org/) y [Simple JWT](https://django-rest-framework-simplejwt.readthedocs.io/), y verificadas ejecutando `python manage.py check`, `python manage.py migrate`, `python manage.py test ferreteria -v 2` y la colección de 14 peticiones en Postman.

---

## 2. Registro completo de prompts utilizados

### Prompt 1 — Implementación de Etapas 1 a 4, recomendaciones de seguridad JWT y colección de pruebas

> **Prompt enviado:**
> *"necesito la ayuda para completar lo siguiente para mi proyecto en el cual la etapa 0 ya fue completada pero necesito concluir con las demas etapas [enunciado completo de Etapas 0 a 4, incluyendo endpoints de lectura, escritura con validaciones 400, autenticación JWT con recomendaciones de seguridad y colección de pruebas con registro en `pruebas_api.md`] (+ proyecto comprimido `-lvarez-ti3041-es4-.zip`)."*

- **¿Para qué se utilizó?**
  - Revisar el estado real del repositorio tras la Etapa 0.
  - Implementar de forma incremental las Etapas 1, 2, 3 y 4 con sus respectivos commits (`etapa-1-lectura`, `etapa-2-escritura`, `etapa-3-jwt`, `entrega-final`).
  - Solicitar recomendaciones de seguridad específicas para DRF y SimpleJWT (expiración y refresco de tokens, permisos por método y manejo de errores) para validarlas contra la documentación oficial.
  - Generar la colección de pruebas de la API y ejecutar las verificaciones documentando código esperado vs. obtenido en `pruebas_api.md`.
- **¿Cómo sirvió en el proyecto?**
  - Permitió detectar y corregir un error crítico heredado de la configuración inicial en `config/settings.py`: se había registrado `'djangorestframework'` y `'djangorestframework_simplejwt'` en `INSTALLED_APPS`, provocando `ModuleNotFoundError`, lo cual se corrigió a `'rest_framework'` y `'rest_framework_simplejwt'`.
  - Estructuró limpiamente el código separando `serializers.py`, `api_views.py`, `api_urls.py` y `api_exceptions.py` sin romper las vistas web existentes de la ES3.
  - Aplicó medidas de seguridad oficiales: `ACCESS_TOKEN_LIFETIME` de 15 minutos, `ROTATE_REFRESH_TOKENS = True`, `BLACKLIST_AFTER_ROTATION = True` (migrando `token_blacklist`), `IsAuthenticatedOrReadOnly`, throttling (`AnonRateThrottle` / `UserRateThrottle`) y respuestas JSON consistentes para errores.
  - Dejó verificados `9/9` tests automatizados en `ferreteria/tests.py` y `14/14` casos de prueba en `pruebas_api.md`.

---

### Prompt 2 — Desglose archivo por archivo por cada etapa

> **Prompt enviado:**
> *"podrias mostrarme aqui cada archivo con el codigo a subir cambios para cada etapa especificamente?"*

- **¿Para qué se utilizó?**
  - Obtener el detalle exacto de cada archivo creado o modificado en cada etapa junto con los comandos `git add`, `git commit` y `python manage.py migrate` correspondientes.
- **¿Cómo sirvió en el proyecto?**
  - Permitió revisar y comprender cada cambio línea por línea antes de aplicarlo al repositorio local.
  - Garantizó un historial de commits limpio, trazable y fiel a la secuencia exigida por la rúbrica (`etapa-0-drf` → `etapa-1-lectura` → `etapa-2-escritura` → `etapa-3-jwt` → `entrega-final`).

---

### Prompt 3 — Guía de uso e importación en Postman y VS Code

> **Prompt enviado:**
> *"pero como puedo usar postamn o la extencion de postman en visual studio code? [referencia a las instrucciones de `pruebas_api.md` sobre levantar `runserver`, importar `coleccion_api_postman.json`, configurar variables y ejecutar del 01 al 14]."*

- **¿Para qué se utilizó?**
  - Conocer el procedimiento paso a paso para ejecutar la colección de pruebas usando la extensión oficial de Postman en Visual Studio Code (así como alternativas con Thunder Client y Postman de escritorio).
- **¿Cómo sirvió en el proyecto?**
  - Aclaró cómo iniciar `python manage.py runserver` en una terminal paralela, dónde configurar las variables de colección (`username` y `password`) y guardarlas con `Ctrl + S`, cómo restablecer la contraseña del superusuario con `changepassword` si fuese necesario y cómo funcionan los scripts automáticos que encadenan `access_token`, `refresh_token` y `producto_id` entre las peticiones `01` a `14`.

---

### Prompt 4 — Depuración del error de importación de `coleccion_api_postman.json`

> **Prompt enviado:**
> *"cuando intento importarlo en la extension de postman coleccion_api_postman.json. me da este error Could not import collection. Please try again."*

- **¿Para qué se utilizó?**
  - Diagnosticar y corregir el fallo real producido al intentar importar el archivo JSON de la colección en la extensión de Postman para VS Code.
- **¿Cómo sirvió en el proyecto?**
  - Evidenció la importancia de probar siempre las salidas generadas por IA en herramientas reales: el validador estricto del esquema Postman v2.1.0 rechazaba el campo `_postman_id` (que contenía caracteres no hexadecimales en lugar de un UUIDv4 válido) y prefería el objeto `url` estructurado (`raw`, `host`, `path`) junto a `response: []` y `options.raw.language: "json"`.
  - Tras regenerar `coleccion_api_postman.json` cumpliendo estrictamente el esquema v2.1.0 y validarlo con Python (`json` + `uuid.UUID`), la colección quedó completamente importable y funcional en Postman.

---

### Prompt 5 — Elaboración de este anexo de uso de IA

> **Prompt enviado:**
> *"bien ahora necesito un md de anexo de uso de IA pero con todos los promts que yo he hecho y para que y como sirve"*

- **¿Para qué se utilizó?**
  - Consolidar el historial real de prompts en un documento Markdown estructurado para adjuntarlo al repositorio como respaldo metodológico.
- **¿Cómo sirvió en el proyecto?**
  - Deja constancia clara y verificable del proceso completo de colaboración con IA, diferenciando qué se pidió, qué se aprendió, qué se validó contra documentación oficial y qué errores se detectaron y corrigieron durante las pruebas.

---

## 3. Resumen de aportes y validaciones

| Aspecto | Aporte de la IA | Validación / Corrección aplicada |
| --- | --- | --- |
| Configuración DRF | Detección del error en `INSTALLED_APPS` | Verificado con `python manage.py check` (0 errores) |
| Endpoints CRUD + Validaciones | `ProductoSerializer` y vistas genéricas DRF | Probado con casos válidos (`200`/`201`/`204`) e inválidos (`400`/`404`) |
| Seguridad JWT | Expiración corta, rotación + blacklist, `IsAuthenticatedOrReadOnly`, throttling y manejo JSON de errores | Contrastado con docs oficiales de DRF y SimpleJWT; migraciones de `token_blacklist` ejecutadas y probadas (`401` al reusar refresh rotado) |
| Pruebas de API | Colección Postman v2.1, comandos `curl` y `APITestCase` | `9/9` tests en Django, `14/14` casos en `pruebas_api.md` y corrección de esquema UUIDv4/`url` tras error real al importar en Postman VS Code |