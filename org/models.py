
from django.db import models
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
