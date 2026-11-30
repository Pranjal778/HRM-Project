from django.db import models
from common.models import TenantModel

class Organization(TenantModel):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name