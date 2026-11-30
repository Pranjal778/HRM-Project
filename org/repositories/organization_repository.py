
from org.models import Organization


class OrganizationRepository:

    @staticmethod
    def create(tenant, name):
        return Organization.objects.create(
            tenant=tenant,
            name=name
        )

    @staticmethod
    def get_by_tenant(tenant_id):
        return Organization.objects.filter(
            tenant_id=tenant_id
        )

    @staticmethod
    def get_by_id(organization_id, tenant_id):
        return Organization.objects.filter(
            id=organization_id,
            tenant_id=tenant_id
        ).first()

    @staticmethod
    def update(organization, name):
        organization.name = name
        organization.save(update_fields=["name"])
        return organization

    @staticmethod
    def delete(organization):
        organization.delete()
