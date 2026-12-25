from django.db.models.deletion import ProtectedError
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import exception_handler


def api_exception_handler(exc, context):
    if isinstance(exc, ProtectedError):
        return Response(
            {"detail": "存在关联数据，禁止删除"},
            status=status.HTTP_400_BAD_REQUEST,
        )
    return exception_handler(exc, context)
