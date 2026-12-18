from django.db import connection
from django.db.utils import OperationalError
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView


class HealthView(APIView):
    """Liveness/readiness probe for Docker, ALB, and uptime monitors. No auth."""

    authentication_classes = ()
    permission_classes = [AllowAny]
    throttle_classes = ()

    def get(self, request, **kwargs):
        checks = {"database": "ok"}
        http_status = status.HTTP_200_OK
        try:
            connection.ensure_connection()
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
                cursor.fetchone()
        except OperationalError:
            checks["database"] = "error"
            http_status = status.HTTP_503_SERVICE_UNAVAILABLE

        payload = {
            "status": "ok" if http_status == status.HTTP_200_OK else "error",
            "checks": checks,
        }
        return Response(payload, status=http_status)
