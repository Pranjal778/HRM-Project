from datetime import date

from django.db import transaction
from django.db.models import ProtectedError
from django.contrib.postgres.fields.ranges import DateRange

from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.fields import DateField

from org.models import (
    LegalEntity,
    Location,
    CostCenter,
    Job,
    JobFamily,
    Grade,
    OrgUnit,
    OrgUnitVersion,
    Position,
    PositionVersion,
)

from .serializers import (
    LegalEntitySerializer,
    LocationSerializer,
    CostCenterSerializer,
    JobSerializer,
    JobFamilySerializer,
    GradeSerializer,
    OrgUnitSerializer,
    OrgUnitVersionSerializer,
    PositionSerializer,
    PositionVersionSerializer,
    OrgUnitVersionUpdateSerializer,
    PositionVersionUpdateSerializer,
    PositionCreateSerializer,
)


# --------------------------------------------------
# TENANT-SCOPED BASE VIEWSET
# --------------------------------------------------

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
        serializer.save(tenant_id=self.get_tenant_id())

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


# --------------------------------------------------
# DAY 4 CRUD VIEWSETS
# --------------------------------------------------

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


# --------------------------------------------------
# EFFECTIVE DATE HELPERS
# --------------------------------------------------

def get_effective_date(request):
    raw_date = request.data.get("effective_from")

    if not raw_date:
        raise ValidationError({
            "effective_from": "This field is required."
        })

    try:
        return DateField().run_validation(raw_date)
    except ValidationError:
        raise ValidationError({
            "effective_from": "Enter a valid date in YYYY-MM-DD format."
        })


def resolve_related(model, value, tenant_id, field_name):
    if value is None:
        return None

    try:
        return model.objects.get(
            pk=value,
            tenant_id=tenant_id
        )
    except (model.DoesNotExist, ValueError, TypeError):
        raise ValidationError({
            field_name: "Invalid record or record belongs to another tenant."
        })


def apply_effective_version(
    instance,
    version_model,
    parent_field,
    serializer_class,
    tenant_id,
    effective_from,
    version_data,
    version_fields,
):
    with transaction.atomic():

        versions = version_model.objects.filter(
            tenant_id=tenant_id,
            **{parent_field: instance}
        ).order_by("valid_period")

        current_version = None

        for version in versions:
            period = version.valid_period

            if (
                period.lower is not None
                and period.lower <= effective_from
                and (
                    period.upper is None
                    or effective_from < period.upper
                )
            ):
                current_version = version
                break

        if current_version is None:
            raise ValidationError({
                "error": "No existing version covers this effective date."
            })

        old_start = current_version.valid_period.lower
        old_end = current_version.valid_period.upper

        # Preserve existing version values.
        new_data = {
            field: getattr(current_version, field)
            for field in version_fields
        }

        # Apply only the submitted changes.
        new_data.update(version_data)

        # Replace the current version or split its date range.
        if effective_from == old_start:
            current_version.delete()
        else:
            current_version.valid_period = DateRange(
                old_start,
                effective_from,
                bounds="[)"
            )
            current_version.save(update_fields=["valid_period"])

        new_data[parent_field] = instance
        new_data["tenant_id"] = tenant_id
        new_data["valid_period"] = DateRange(
            effective_from,
            old_end,
            bounds="[)"
        )

        new_version = version_model.objects.create(**new_data)

    return serializer_class(new_version).data


# --------------------------------------------------
# ORG UNIT PARENT VALIDATION
# --------------------------------------------------

def validate_org_unit_parent_cycle(
    org_unit,
    parent_org_unit_version,
    tenant_id,
    effective_from
):
    """
    Validate the parent hierarchy using OrgUnitVersion records.

    OrgUnitVersion.parent_org_unit is a self-referencing
    ForeignKey to OrgUnitVersion, not OrgUnit.
    """

    if parent_org_unit_version is None:
        return

    if parent_org_unit_version.org_unit_id == org_unit.id:
        raise ValidationError({
            "parent_org_unit": (
                "An organizational unit cannot be its own parent."
            )
        })

    if parent_org_unit_version.tenant_id != tenant_id:
        raise ValidationError({
            "parent_org_unit": (
                "Parent organizational unit must belong to the same tenant."
            )
        })

    visited = {org_unit.id}
    current_version = parent_org_unit_version

    while current_version is not None:

        current_id = current_version.org_unit_id

        # Detect circular relationships.
        if current_id in visited:
            raise ValidationError({
                "parent_org_unit": (
                    "Circular organizational hierarchy is not allowed."
                )
            })

        visited.add(current_id)

        # Confirm the organizational unit is active and belongs to this tenant.
        current_org_unit = OrgUnit.objects.filter(
            id=current_id,
            tenant_id=tenant_id,
            is_active=True
        ).first()

        if current_org_unit is None:
            raise ValidationError({
                "parent_org_unit": (
                    "Parent organizational unit must be active "
                    "and belong to the same tenant."
                )
            })

        # Confirm this ancestor version is valid on the requested date.
        period = current_version.valid_period

        if (
            period.lower is None
            or period.lower > effective_from
            or (
                period.upper is not None
                and effective_from >= period.upper
            )
        ):
            raise ValidationError({
                "parent_org_unit": (
                    "Parent organizational hierarchy is not valid "
                    "for this effective date."
                )
            })

        # Follow the version-to-version parent relationship.
        current_version = current_version.parent_org_unit


# --------------------------------------------------
# ORG UNIT API
# --------------------------------------------------

class OrgUnitViewSet(TenantScopedViewSet):

    queryset = OrgUnit.objects.all()
    serializer_class = OrgUnitSerializer

    def perform_create(self, serializer):
        tenant_id = self.get_tenant_id()

        org_unit = serializer.save(tenant_id=tenant_id)

        OrgUnitVersion.objects.create(
            tenant_id=tenant_id,
            org_unit=org_unit,
            name=org_unit.name,
            valid_period=DateRange(
                date.today(),
                None,
                bounds="[)"
            )
        )

    def partial_update(self, request, *args, **kwargs):
        instance = self.get_object()
        tenant_id = self.get_tenant_id()
        effective_from = get_effective_date(request)

        data = request.data.copy()
        data.pop("effective_from", None)

        input_serializer = OrgUnitVersionUpdateSerializer(
            data=data,
            partial=True
        )
        input_serializer.is_valid(raise_exception=True)

        version_data = dict(input_serializer.validated_data)

        if not version_data:
            raise ValidationError({
                "error": "Provide at least one version field to update."
            })

        # Resolve the parent OrgUnit ID to its effective OrgUnitVersion.
        if "parent_org_unit" in version_data:

            parent_id = version_data["parent_org_unit"]
            parent_org_unit_version = None

            if parent_id is not None:

                parent_org_unit = OrgUnit.objects.filter(
                    id=parent_id,
                    tenant_id=tenant_id,
                    is_active=True
                ).first()

                if parent_org_unit is None:
                    raise ValidationError({
                        "parent_org_unit": (
                            "Parent organizational unit does not exist, "
                            "is inactive, or belongs to another tenant."
                        )
                    })

                parent_org_unit_version = OrgUnitVersion.objects.filter(
                    org_unit=parent_org_unit,
                    tenant_id=tenant_id,
                    valid_period__contains=effective_from
                ).first()

                if parent_org_unit_version is None:
                    raise ValidationError({
                        "parent_org_unit": (
                            "Parent organizational unit has no active "
                            "version for this effective date."
                        )
                    })

            # Validate self-parenting and circular hierarchy.
            validate_org_unit_parent_cycle(
                org_unit=instance,
                parent_org_unit_version=parent_org_unit_version,
                tenant_id=tenant_id,
                effective_from=effective_from
            )

            # IMPORTANT: Store the OrgUnitVersion instance, not OrgUnit.
            version_data["parent_org_unit"] = parent_org_unit_version

        result = apply_effective_version(
            instance=instance,
            version_model=OrgUnitVersion,
            parent_field="org_unit",
            serializer_class=OrgUnitVersionSerializer,
            tenant_id=tenant_id,
            effective_from=effective_from,
            version_data=version_data,
            version_fields=[
                "name",
                "head_employment_id",
                "head_position_id",
                "parent_org_unit",
            ],
        )

        return Response({
            "message": "Org unit version updated successfully.",
            "version": result
        })

    @action(detail=True, methods=["get"])
    def history(self, request, pk=None):
        org_unit = self.get_object()

        versions = OrgUnitVersion.objects.filter(
            tenant_id=self.get_tenant_id(),
            org_unit=org_unit
        ).order_by("valid_period")

        return Response(
            OrgUnitVersionSerializer(
                versions,
                many=True
            ).data
        )


# --------------------------------------------------
# POSITION API
# --------------------------------------------------

class PositionViewSet(TenantScopedViewSet):

    queryset = Position.objects.all()
    serializer_class = PositionSerializer

    def create(self, request, *args, **kwargs):
        tenant_id = self.get_tenant_id()

        input_serializer = PositionCreateSerializer(
            data=request.data,
            context={
        "tenant_id": tenant_id
    }
        )
        input_serializer.is_valid(raise_exception=True)

        data = input_serializer.validated_data

        effective_from = data["effective_from"]

        version_fields = [
            "job",
            "org_unit",
            "location",
            "grade",
            "cost_center",
            "reports_to_position",
            "headcount_budget",
            "fte_budget",
            "allow_overfill",
            "status",
            "custom",
        ]

        related_models = {
            "job": Job,
            "org_unit": OrgUnit,
            "location": Location,
            "grade": Grade,
            "cost_center": CostCenter,
            "reports_to_position": Position,
        }

        version_data = {
            field: data[field]
            for field in version_fields
            if field in data
        }

        for field, model in related_models.items():
            if field in version_data:
                version_data[field] = resolve_related(
                    model,
                    version_data[field],
                    tenant_id,
                    field
                )

        with transaction.atomic():

            position = Position.objects.create(
                tenant_id=tenant_id,
                code=data["code"]
            )

            PositionVersion.objects.create(
                tenant_id=tenant_id,
                position=position,
                valid_period=DateRange(
                    effective_from,
                    None,
                    bounds="[)"
                ),
                **version_data
            )

        return Response(
            self.get_serializer(position).data,
            status=status.HTTP_201_CREATED
        )

    def partial_update(self, request, *args, **kwargs):
        instance = self.get_object()
        tenant_id = self.get_tenant_id()
        effective_from = get_effective_date(request)

        data = request.data.copy()
        data.pop("effective_from", None)

        input_serializer = PositionVersionUpdateSerializer(
            data=data,
            partial=True
        )
        input_serializer.is_valid(raise_exception=True)

        version_data = dict(input_serializer.validated_data)

        if not version_data:
            raise ValidationError({
                "error": "Provide at least one position field to update."
            })

        related_models = {
            "job": Job,
            "org_unit": OrgUnit,
            "location": Location,
            "grade": Grade,
            "cost_center": CostCenter,
            "reports_to_position": Position,
        }

        for field, model in related_models.items():
            if field in version_data:
                version_data[field] = resolve_related(
                    model,
                    version_data[field],
                    tenant_id,
                    field
                )

        result = apply_effective_version(
            instance=instance,
            version_model=PositionVersion,
            parent_field="position",
            serializer_class=PositionVersionSerializer,
            tenant_id=tenant_id,
            effective_from=effective_from,
            version_data=version_data,
            version_fields=[
                "job",
                "org_unit",
                "location",
                "grade",
                "cost_center",
                "reports_to_position",
                "headcount_budget",
                "fte_budget",
                "allow_overfill",
                "status",
                "custom",
            ],
        )

        return Response({
            "message": "Position version updated successfully.",
            "version": result
        })

    @action(detail=True, methods=["get"])
    def history(self, request, pk=None):
        position = self.get_object()

        versions = PositionVersion.objects.filter(
            tenant_id=self.get_tenant_id(),
            position=position
        ).order_by("valid_period")

        return Response(
            PositionVersionSerializer(
                versions,
                many=True
            ).data
        )