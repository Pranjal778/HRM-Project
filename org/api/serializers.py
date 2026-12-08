
from rest_framework import serializers
from decimal import Decimal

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


class LegalEntitySerializer(serializers.ModelSerializer):
    class Meta:
        model = LegalEntity
        fields = "__all__"
        read_only_fields = ("tenant",)


class LocationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Location
        fields = "__all__"
        read_only_fields = ("tenant",)


class CostCenterSerializer(serializers.ModelSerializer):
    class Meta:
        model = CostCenter
        fields = "__all__"
        read_only_fields = ("tenant",)


class JobSerializer(serializers.ModelSerializer):
    class Meta:
        model = Job
        fields = "__all__"
        read_only_fields = ("tenant",)


class JobFamilySerializer(serializers.ModelSerializer):
    class Meta:
        model = JobFamily
        fields = "__all__"
        read_only_fields = ("tenant",)


class GradeSerializer(serializers.ModelSerializer):

    def validate(self, attrs):
        band_min = attrs.get(
            "band_min",
            getattr(self.instance, "band_min", None)
        )

        band_mid = attrs.get(
            "band_mid",
            getattr(self.instance, "band_mid", None)
        )

        band_max = attrs.get(
            "band_max",
            getattr(self.instance, "band_max", None)
        )

        if band_min is not None and band_max is not None:
            if band_min > band_max:
                raise serializers.ValidationError({
                    "band_min": "Minimum salary cannot exceed maximum salary."
                })

        if band_mid is not None:
            if band_min is not None and band_mid < band_min:
                raise serializers.ValidationError({
                    "band_mid": "Midpoint cannot be below minimum salary."
                })

            if band_max is not None and band_mid > band_max:
                raise serializers.ValidationError({
                    "band_mid": "Midpoint cannot exceed maximum salary."
                })

        return attrs

    class Meta:
        model = Grade
        fields = "__all__"
        read_only_fields = ("tenant",)

# Organizational Unit Serializers

class OrgUnitVersionSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrgUnitVersion
        fields = "__all__"
        read_only_fields = ("tenant", "org_unit", "valid_period")


class OrgUnitSerializer(serializers.ModelSerializer):
    versions = OrgUnitVersionSerializer(many=True, read_only=True)

    class Meta:
        model = OrgUnit
        fields = "__all__"
        read_only_fields = ("tenant",)


# Position Serializers

class PositionVersionSerializer(serializers.ModelSerializer):
    class Meta:
        model = PositionVersion
        fields = "__all__"
        read_only_fields = ("tenant", "position", "valid_period")


class PositionSerializer(serializers.ModelSerializer):
    versions = PositionVersionSerializer(many=True, read_only=True)

    class Meta:
        model = Position
        fields = "__all__"
        read_only_fields = ("tenant",)


# Effective-Dated Update Input Serializers

class OrgUnitVersionUpdateSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=100, required=False)

    parent_org_unit = serializers.IntegerField(
        required=False,
        allow_null=True
    )

    head_employment_id = serializers.UUIDField(
        required=False,
        allow_null=True
    )

    head_position_id = serializers.UUIDField(
        required=False,
        allow_null=True
    )


class PositionVersionUpdateSerializer(serializers.Serializer):
    job = serializers.IntegerField(required=False)
    org_unit = serializers.IntegerField(required=False)
    location = serializers.IntegerField(required=False)
    grade = serializers.IntegerField(required=False)
    cost_center = serializers.IntegerField(required=False)

    reports_to_position = serializers.IntegerField(
        required=False,
        allow_null=True
    )

    headcount_budget = serializers.IntegerField(
        required=False,
        min_value=1
    )

    fte_budget = serializers.DecimalField(
    max_digits=5,
    decimal_places=2,
    min_value=Decimal("0.01"),
    required=False
)
    

    allow_overfill = serializers.BooleanField(required=False)

    status = serializers.ChoiceField(
        choices=["ACTIVE", "FROZEN", "CLOSED"],
        required=False
    )

    custom = serializers.JSONField(required=False)

class PositionCreateSerializer(PositionVersionUpdateSerializer):
    code = serializers.CharField(max_length=20)
    effective_from = serializers.DateField()

    job = serializers.IntegerField(required=True)
    org_unit = serializers.IntegerField(required=True)
    location = serializers.IntegerField(required=True)
    grade = serializers.IntegerField(required=True)
    cost_center = serializers.IntegerField(required=True)

    def validate_code(self, value):
        tenant_id = self.context.get("tenant_id")

        if tenant_id is not None:
            if Position.objects.filter(
                tenant_id=tenant_id,
                code=value
            ).exists():
                raise serializers.ValidationError(
                    "A position with this code already exists for this tenant."
                )

        return value

