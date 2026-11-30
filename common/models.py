from django.db import models

class TenantModel(models.Model):
    tenant = models.ForeignKey(
        'tenant.Tenant',
        on_delete=models.CASCADE,
        related_name='%(app_label)s_%(class)s_records'
    )

    class Meta:
        abstract = True