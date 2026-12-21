from django.shortcuts import render

# Create your views here.
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAdminUser
from rest_framework import status

from .models import AuditLog
from .serializers import AuditLogSerializer

from drf_spectacular.utils import (
    extend_schema,
    OpenApiParameter
)
class AuditLogListView(APIView):

    permission_classes = [IsAdminUser]
    @extend_schema(
    tags=['Audit'],
    summary='View system audit logs',
    parameters=[
        OpenApiParameter(
            name='action',
            type=str,
            required=False
        ),
        OpenApiParameter(
            name='actor_type',
            type=str,
            required=False
        ),
        OpenApiParameter(
            name='status',
            type=str,
            required=False
        )
    ],
    responses={200: dict, 403: dict}
)

    def get(self, request):

        logs = AuditLog.objects.all()

        action = request.query_params.get('action')

        actor_type = request.query_params.get(
            'actor_type'
        )

        log_status = request.query_params.get('status')

        if action:
            logs = logs.filter(action=action)

        if actor_type:
            logs = logs.filter(actor_type=actor_type)

        if log_status:
            logs = logs.filter(status=log_status)

        serializer = AuditLogSerializer(
            logs[:100],
            many=True
        )

        return Response({
            "success": True,
            "count": logs.count(),
            "data": serializer.data
        }, status=status.HTTP_200_OK)