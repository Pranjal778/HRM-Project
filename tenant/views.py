
import json

from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt

from tenant.repositories.tenant_repository import TenantRepository


@csrf_exempt
@require_http_methods(["GET", "POST"])
def tenant_home(request):

    # GET: Retrieve all tenants
    if request.method == "GET":
        tenants = TenantRepository.get_all().values(
            "id",
            "name",
            "is_active",
            "created_at"
        )

        return JsonResponse({
            "tenants": list(tenants)
        })

    # POST: Create a new tenant
    try:
        data = json.loads(request.body)

        name = data.get("name")

        if not isinstance(name, str) or not name.strip():
            return JsonResponse(
                {"error": "Tenant name is required"},
                status=400
            )

        tenant = TenantRepository.create(
            name=name.strip()
        )

        return JsonResponse({
            "message": "Tenant created successfully",
            "tenant": {
                "id": tenant.id,
                "name": tenant.name,
                "is_active": tenant.is_active,
                "created_at": tenant.created_at.isoformat()
            }
        }, status=201)

    except json.JSONDecodeError:
        return JsonResponse(
            {"error": "Invalid JSON data"},
            status=400
        )

