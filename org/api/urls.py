
from rest_framework.routers import DefaultRouter

from .views import (
    LegalEntityViewSet,
    LocationViewSet,
    CostCenterViewSet,
    JobViewSet,
    JobFamilyViewSet,
    GradeViewSet,
    OrgUnitViewSet,
    PositionViewSet,
)

router = DefaultRouter()

router.register("legal-entities", LegalEntityViewSet, basename="legal-entity")
router.register("locations", LocationViewSet, basename="location")
router.register("cost-centers", CostCenterViewSet, basename="cost-center")
router.register("jobs", JobViewSet, basename="job")
router.register("job-families", JobFamilyViewSet, basename="job-family")
router.register("grades", GradeViewSet, basename="grade")

# Day 5 endpoints
router.register("org-units", OrgUnitViewSet, basename="org-unit")
router.register("positions", PositionViewSet, basename="position")

urlpatterns = router.urls
