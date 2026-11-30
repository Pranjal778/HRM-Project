
from tenant.models import Tenant


class TenantRepository:

    @staticmethod
    def create(name):
        return Tenant.objects.create(
            name=name
        )

    @staticmethod
    def get_all():
        return Tenant.objects.all()

    @staticmethod
    def get_by_id(tenant_id):
        return Tenant.objects.filter(
            id=tenant_id
        ).first()

    @staticmethod
    def get_active():
        return Tenant.objects.filter(
            is_active=True
        )

