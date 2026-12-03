
from django.db import models
from django.db.models import F
from django.contrib.postgres.constraints import ExclusionConstraint
from django.contrib.postgres.fields import DateRangeField, RangeOperators

from common.models import TenantModel


class Organization(TenantModel):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name


class LegalEntity(TenantModel):
    code = models.CharField(max_length=20)
    name = models.CharField(max_length=100)
    is_active = models.BooleanField(default=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["tenant", "code"],
                name="unique_legal_entity_code_per_tenant"
            )
        ]

    def __str__(self):
        return self.name


class Location(TenantModel):
    code = models.CharField(max_length=20)
    name = models.CharField(max_length=100)
    legal_entity = models.ForeignKey(
        LegalEntity,
        on_delete=models.PROTECT,
        related_name="locations"
    )
    is_active = models.BooleanField(default=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["tenant", "code"],
                name="unique_location_code_per_tenant"
            )
        ]

    def __str__(self):
        return self.name


class CostCenter(TenantModel):
    code = models.CharField(max_length=20)
    name = models.CharField(max_length=100)
    legal_entity = models.ForeignKey(
        LegalEntity,
        on_delete=models.PROTECT,
        related_name="cost_centers"
    )
    owner_employment_id = models.UUIDField(
        null=True,
        blank=True
    )
    is_active = models.BooleanField(default=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["tenant", "code"],
                name="unique_cost_center_code_per_tenant"
            )
        ]

    def __str__(self):
        return self.name


class JobFamily(TenantModel):
    code = models.CharField(max_length=20)
    name = models.CharField(max_length=100)
    is_active = models.BooleanField(default=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["tenant", "code"],
                name="unique_job_family_code_per_tenant"
            )
        ]

    def __str__(self):
        return self.name


class Grade(TenantModel):
    code = models.CharField(max_length=20)
    name = models.CharField(max_length=100)

    rank = models.PositiveIntegerField(default=1)

    currency = models.CharField(
        max_length=3,
        default="NPR"
    )

    band_min = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True
    )

    band_mid = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True
    )

    band_max = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True
    )

    is_active = models.BooleanField(default=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["tenant", "code"],
                name="unique_grade_code_per_tenant"
            ),
            models.CheckConstraint(
                condition=(
                    models.Q(band_min__isnull=True)
                    | models.Q(band_max__isnull=True)
                    | models.Q(band_min__lte=F("band_max"))
                ),
                name="grade_band_min_lte_max"
            ),
        ]

    def __str__(self):
        return self.name

   

class Job(TenantModel):
    code = models.CharField(max_length=20)
    title = models.CharField(max_length=100)
    job_family = models.ForeignKey(
        JobFamily,
        on_delete=models.PROTECT,
        related_name="jobs"
    )
    grade = models.ForeignKey(
        Grade,
        on_delete=models.PROTECT,
        related_name="jobs"
    )
    is_active = models.BooleanField(default=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["tenant", "code"],
                name="unique_job_code_per_tenant"
            )
        ]

    def __str__(self):
        return self.title


# Organizational Unit


class OrgUnit(TenantModel):
    code = models.CharField(max_length=20)
    name = models.CharField(max_length=100)
    is_active = models.BooleanField(default=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["tenant", "code"],
                name="unique_org_unit_code_per_tenant"
            )
        ]

    def __str__(self):
        return f"{self.code} - {self.name}"


class OrgUnitVersion(TenantModel):
    org_unit = models.ForeignKey(
        OrgUnit,
        on_delete=models.CASCADE,
        related_name="versions"
    )

    parent_org_unit = models.ForeignKey(
        "self",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="child_versions"
    )

    name = models.CharField(max_length=100)
    valid_period = DateRangeField()

    # Employment and position UUID stubs
    head_employment_id = models.UUIDField(
        null=True,
        blank=True
    )

    head_position_id = models.UUIDField(
        null=True,
        blank=True
    )

    class Meta:
        constraints = [
            ExclusionConstraint(
                name="exclude_overlapping_org_unit_versions",
                expressions=[
                    (F("tenant"), RangeOperators.EQUAL),
                    (F("org_unit"), RangeOperators.EQUAL),
                    ("valid_period", RangeOperators.OVERLAPS),
                ],
            )
        ]

    def __str__(self):
        return f"{self.org_unit.code} - {self.name}"


# Position Management


class Position(TenantModel):
    code = models.CharField(max_length=20)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["tenant", "code"],
                name="unique_position_code_per_tenant"
            )
        ]

    def __str__(self):
        return self.code


class PositionVersion(TenantModel):

    STATUS_CHOICES = [
        ("ACTIVE", "Active"),
        ("FROZEN", "Frozen"),
        ("CLOSED", "Closed"),
    ]

    position = models.ForeignKey(
        Position,
        on_delete=models.CASCADE,
        related_name="versions"
    )

    valid_period = DateRangeField()

    job = models.ForeignKey(
        Job,
        on_delete=models.PROTECT,
        related_name="position_versions"
    )

    org_unit = models.ForeignKey(
        OrgUnit,
        on_delete=models.PROTECT,
        related_name="position_versions"
    )

    location = models.ForeignKey(
        Location,
        on_delete=models.PROTECT,
        related_name="position_versions"
    )

    grade = models.ForeignKey(
        Grade,
        on_delete=models.PROTECT,
        related_name="position_versions"
    )

    cost_center = models.ForeignKey(
        CostCenter,
        on_delete=models.PROTECT,
        related_name="position_versions"
    )

    reports_to_position = models.ForeignKey(
        Position,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="subordinate_positions"
    )

    headcount_budget = models.PositiveIntegerField(default=1)

    fte_budget = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=1
    )

    allow_overfill = models.BooleanField(default=False)

    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default="ACTIVE"
    )

    custom = models.JSONField(default=dict, blank=True)

    class Meta:
        constraints = [
            ExclusionConstraint(
                name="exclude_overlapping_position_versions",
                expressions=[
                    (F("tenant"), RangeOperators.EQUAL),
                    (F("position"), RangeOperators.EQUAL),
                    ("valid_period", RangeOperators.OVERLAPS),
                ],
            ),
            models.CheckConstraint(
                condition=models.Q(headcount_budget__gt=0),
                name="position_headcount_budget_positive"
            ),
            models.CheckConstraint(
                condition=models.Q(fte_budget__gt=0),
                name="position_fte_budget_positive"
            ),
        ]

    def __str__(self):
        return f"{self.position.code} - {self.job.title}"
