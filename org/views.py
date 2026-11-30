
import json

from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt

from tenant.models import Tenant
from org.repositories.organization_repository import OrganizationRepository


@csrf_exempt
@require_http_methods(["GET", "POST"])
def org_home(request):

    if request.method == "GET":
        tenant_id = request.GET.get("tenant_id")

        if not tenant_id:
            return JsonResponse(
                {"error": "tenant_id is required"}, status=400
            )

        if not tenant_id.isdigit():
            return JsonResponse(
                {"error": "tenant_id must be a valid number"}, status=400
            )

        organizations = OrganizationRepository.get_by_tenant(
            int(tenant_id)
        ).values("id", "name", "tenant_id")

        return JsonResponse({
            "organizations": list(organizations)
        })

    try:
        data = json.loads(request.body)
        tenant_id = data.get("tenant_id")
        name = data.get("name")

        if tenant_id is None or tenant_id == "":
            return JsonResponse(
                {"error": "tenant_id is required"}, status=400
            )

        if (
            not isinstance(tenant_id, (int, str))
            or isinstance(tenant_id, bool)
            or not str(tenant_id).isdigit()
        ):
            return JsonResponse(
                {"error": "tenant_id must be a valid number"}, status=400
            )

        if not isinstance(name, str) or not name.strip():
            return JsonResponse(
                {"error": "Organization name is required"}, status=400
            )

        tenant = Tenant.objects.filter(
            id=int(tenant_id),
            is_active=True
        ).first()

        if not tenant:
            return JsonResponse(
                {"error": "Tenant not found or inactive"}, status=404
            )

        organization = OrganizationRepository.create(
            tenant=tenant,
            name=name.strip()
        )

        return JsonResponse({
            "message": "Organization created successfully",
            "organization": {
                "id": organization.id,
                "name": organization.name,
                "tenant_id": organization.tenant_id
            }
        }, status=201)

    except json.JSONDecodeError:
        return JsonResponse(
            {"error": "Invalid JSON data"}, status=400
        )


@csrf_exempt
@require_http_methods(["PUT", "DELETE"])
def org_detail(request, organization_id):

    tenant_id = request.GET.get("tenant_id")

    if not tenant_id:
        return JsonResponse(
            {"error": "tenant_id is required"}, status=400
        )

    if not tenant_id.isdigit():
        return JsonResponse(
            {"error": "tenant_id must be a valid number"}, status=400
        )

    organization = OrganizationRepository.get_by_id(
        organization_id,
        int(tenant_id)
    )

    if not organization:
        return JsonResponse(
            {"error": "Organization not found"}, status=404
        )

    if request.method == "PUT":
        try:
            data = json.loads(request.body)
            name = data.get("name")

            if not isinstance(name, str) or not name.strip():
                return JsonResponse(
                    {"error": "Organization name is required"}, status=400
                )

            organization = OrganizationRepository.update(
                organization,
                name.strip()
            )

            return JsonResponse({
                "message": "Organization updated successfully",
                "organization": {
                    "id": organization.id,
                    "name": organization.name,
                    "tenant_id": organization.tenant_id
                }
            })

        except json.JSONDecodeError:
            return JsonResponse(
                {"error": "Invalid JSON data"}, status=400
            )

    OrganizationRepository.delete(organization)

    return JsonResponse({
        "message": "Organization deleted successfully"
    })
