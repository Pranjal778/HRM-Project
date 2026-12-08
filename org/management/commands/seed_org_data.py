from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from tenant.models import Tenant
from org.models import LegalEntity, Location


class Command(BaseCommand):
    help = "Seed initial legal entity and location data for a tenant."

    def add_arguments(self, parser):
        parser.add_argument(
            "--tenant-id",
            type=int,
            default=1,
            help="ID of the tenant to seed (default: 1)."
        )

    @transaction.atomic
    def handle(self, *args, **options):
        tenant_id = options["tenant_id"]

        try:
            tenant = Tenant.objects.get(
                id=tenant_id,
                is_active=True
            )
        except Tenant.DoesNotExist:
            raise CommandError(
                f"Active tenant with ID {tenant_id} does not exist."
            )

        legal_entity, entity_created = LegalEntity.objects.get_or_create(
            tenant=tenant,
            code="HRM-LE-001",
            defaults={
                "name": "HRM Company Pvt. Ltd.",
                "is_active": True,
            }
        )

        location, location_created = Location.objects.get_or_create(
            tenant=tenant,
            code="HRM-LOC-001",
            defaults={
                "name": "Kathmandu Head Office",
                "legal_entity": legal_entity,
                "is_active": True,
            }
        )

        self.stdout.write(
            self.style.SUCCESS(
                f"Tenant: {tenant.name} (ID: {tenant.id})"
            )
        )

        self.stdout.write(
            self.style.SUCCESS(
                f"Legal Entity: {legal_entity.name} "
                f"(ID: {legal_entity.id}) - "
                f"{'Created' if entity_created else 'Already exists'}"
            )
        )

        self.stdout.write(
            self.style.SUCCESS(
                f"Location: {location.name} "
                f"(ID: {location.id}) - "
                f"{'Created' if location_created else 'Already exists'}"
            )
        )
