
from django.db.models import ProtectedError

from rest_framework import viewsets
from rest_framework.exceptions import ValidationError

from org.models import (
    LegalEntity,
    Location,
    CostCenter,
    Job,
    JobFamily,
    Grade,
)

from .serializers import (
    LegalEntitySerializer,
    LocationSerializer,
    CostCenterSerializer,
    JobSerializer,
    JobFamilySerializer,
    GradeSerializer,
)


class TenantScopedViewSet(viewsets.ModelViewSet):

    def get_tenant_id(self):
        tenant_id = self.request.headers.get("X-Tenant-Id")

        if not tenant_id:
            raise ValidationError({
                "error": "X-Tenant-Id header is required."
            })

        try:
            return int(tenant_id)
        except (ValueError, TypeError):
            raise ValidationError({
                "error": "X-Tenant-Id must be a valid number."
            })

    def get_queryset(self):
        tenant_id = self.get_tenant_id()
        return self.queryset.filter(tenant_id=tenant_id)

    def perform_create(self, serializer):
        tenant_id = self.get_tenant_id()
        serializer.save(tenant_id=tenant_id)

    def perform_destroy(self, instance):
        try:
            instance.delete()
        except ProtectedError:
            raise ValidationError({
                "error": (
                    "Cannot delete this record because it is "
                    "being used by other records."
                )
            })


class LegalEntityViewSet(TenantScopedViewSet):
    queryset = LegalEntity.objects.all()
    serializer_class = LegalEntitySerializer


class LocationViewSet(TenantScopedViewSet):
    queryset = Location.objects.all()
    serializer_class = LocationSerializer


class CostCenterViewSet(TenantScopedViewSet):
    queryset = CostCenter.objects.all()
    serializer_class = CostCenterSerializer


class JobViewSet(TenantScopedViewSet):
    queryset = Job.objects.all()
    serializer_class = JobSerializer


class JobFamilyViewSet(TenantScopedViewSet):
    queryset = JobFamily.objects.all()
    serializer_class = JobFamilySerializer


class GradeViewSet(TenantScopedViewSet):
    queryset = Grade.objects.all()
    serializer_class = GradeSerializer
