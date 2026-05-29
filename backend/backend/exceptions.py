from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import exception_handler as drf_exception_handler


def _to_plain(value):
    if isinstance(value, list):
        return [_to_plain(item) for item in value]
    if isinstance(value, dict):
        return {key: _to_plain(item) for key, item in value.items()}
    return str(value)


def _extract_fields(data):
    if isinstance(data, dict):
        fields = {
            key: _to_plain(value)
            for key, value in data.items()
            if key not in ('code', 'detail', 'fields')
        }
        return fields or None
    if isinstance(data, list):
        return {'non_field_errors': _to_plain(data)}
    return None


def _extract_detail(data, status_code: int) -> str:
    if isinstance(data, dict):
        if 'detail' in data:
            return str(_to_plain(data['detail']))
        if 'non_field_errors' in data:
            non_field_errors = _to_plain(data['non_field_errors'])
            if isinstance(non_field_errors, list) and non_field_errors:
                return str(non_field_errors[0])
        if status_code == status.HTTP_400_BAD_REQUEST:
            return 'Validation error.'
        return 'Request error.'
    if isinstance(data, list):
        plain_list = _to_plain(data)
        if plain_list:
            return str(plain_list[0])
        return 'Validation error.'
    if data is None:
        return 'Request error.'
    return str(_to_plain(data))


def _default_code(exc, status_code: int) -> str:
    if hasattr(exc, 'get_codes'):
        codes = exc.get_codes()
        if isinstance(codes, str):
            return codes.upper()
    if status_code == status.HTTP_400_BAD_REQUEST:
        return 'VALIDATION_ERROR'
    if status_code == status.HTTP_401_UNAUTHORIZED:
        return 'NOT_AUTHENTICATED'
    if status_code == status.HTTP_403_FORBIDDEN:
        return 'PERMISSION_DENIED'
    if status_code == status.HTTP_404_NOT_FOUND:
        return 'NOT_FOUND'
    if status_code == status.HTTP_409_CONFLICT:
        return 'CONFLICT'
    if status_code >= status.HTTP_500_INTERNAL_SERVER_ERROR:
        return 'INTERNAL_SERVER_ERROR'
    return 'API_ERROR'


def custom_exception_handler(exc, context):
    response = drf_exception_handler(exc, context)
    if response is None:
        return Response(
            {'code': 'INTERNAL_SERVER_ERROR', 'detail': 'Internal server error.'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

    data = _to_plain(response.data)
    if isinstance(data, dict) and 'code' in data and 'detail' in data:
        payload = dict(data)
        payload.setdefault('fields', _extract_fields(data))
        if payload.get('fields') is None:
            payload.pop('fields', None)
        response.data = payload
        return response

    payload = {
        'code': _default_code(exc, response.status_code),
        'detail': _extract_detail(data, response.status_code),
    }
    fields = _extract_fields(data)
    if fields is not None:
        payload['fields'] = fields
    response.data = payload
    return response
