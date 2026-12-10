from rest_framework.views import exception_handler


def custom_exception_handler(exc, context):
    """Manejador de excepciones DRF que asegura respuestas JSON consistentes."""
    response = exception_handler(exc, context)

    if response is not None:
        if isinstance(response.data, dict):
            response.data = {
                'status_code': response.status_code,
                **response.data,
            }
        else:
            response.data = {
                'status_code': response.status_code,
                'detail': response.data,
            }

    return response