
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
    is_active = models.BooleanField(default=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["tenant", "code"],
                name="unique_grade_code_per_tenant"
            )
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


# Day 3: Organizational Unit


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
    name = models.CharField(max_length=100)
    valid_period = DateRangeField()

    class Meta:
        constraints = [
            ExclusionConstraint(
                name="exclude_overlapping_org_unit_versions",
                expressions=[
                    (F("org_unit"), RangeOperators.EQUAL),
                    ("valid_period", RangeOperators.OVERLAPS),
                ],
            )
        ]

    def __str__(self):
        return f"{self.org_unit.code} - {self.name}"
