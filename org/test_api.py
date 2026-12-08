
import code
from unicodedata import name

from rest_framework import status
from rest_framework.test import APITestCase

from tenant.models import Tenant
from org.models import LegalEntity, Grade, OrgUnit


class OrganizationAPITestCase(APITestCase):
    """Common setup for organization API tests."""

    def setUp(self):
        self.tenant1 = Tenant.objects.create(
            name="Test Company One"
        )

        self.tenant2 = Tenant.objects.create(
            name="Test Company Two"
        )

        self.client.credentials(
            HTTP_X_TENANT_ID=str(self.tenant1.id)
        )

    def test_tenant_header_is_required(self):
        self.client.credentials()

        response = self.client.get(
            "/v1/org/legal-entities/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

    def test_tenant_can_only_see_own_legal_entities(self):
        LegalEntity.objects.create(
            tenant=self.tenant1,
            code="LE001",
            name="Company One Entity"
        )

        LegalEntity.objects.create(
            tenant=self.tenant2,
            code="LE002",
            name="Company Two Entity"
        )

        response = self.client.get(
            "/v1/org/legal-entities/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(len(response.data), 1)
        self.assertEqual(
            response.data[0]["code"],
            "LE001"
        )

    def test_create_legal_entity(self):
        data = {
            "code": "LE003",
            "name": "New Legal Entity",
            "is_active": True
        }

        response = self.client.post(
            "/v1/org/legal-entities/",
            data,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )

        self.assertTrue(
            LegalEntity.objects.filter(
                tenant=self.tenant1,
                code="LE003"
            ).exists()
        )

    def test_grade_rejects_minimum_greater_than_maximum(self):
        data = {
            "code": "G001",
            "name": "Grade One",
            "rank": 1,
            "currency": "NPR",
            "band_min": "80000.00",
            "band_mid": "90000.00",
            "band_max": "70000.00"
        }

        response = self.client.post(
            "/v1/org/grades/",
            data,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.assertIn("band_min", response.data)

    def test_grade_rejects_midpoint_below_minimum(self):
        data = {
            "code": "G002",
            "name": "Grade Two",
            "rank": 2,
            "currency": "NPR",
            "band_min": "50000.00",
            "band_mid": "40000.00",
            "band_max": "90000.00"
        }

        response = self.client.post(
            "/v1/org/grades/",
            data,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.assertIn("band_mid", response.data)

    def test_grade_rejects_midpoint_above_maximum(self):
        data = {
            "code": "G003",
            "name": "Grade Three",
            "rank": 3,
            "currency": "NPR",
            "band_min": "50000.00",
            "band_mid": "100000.00",
            "band_max": "90000.00"
        }

        response = self.client.post(
            "/v1/org/grades/",
            data,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.assertIn("band_mid", response.data)

    def test_create_grade_with_valid_salary_band(self):
        data = {
            "code": "G004",
            "name": "Grade Four",
            "rank": 4,
            "currency": "NPR",
            "band_min": "40000.00",
            "band_mid": "60000.00",
            "band_max": "80000.00"
        }

        response = self.client.post(
            "/v1/org/grades/",
            data,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )

        self.assertTrue(
            Grade.objects.filter(
                tenant=self.tenant1,
                code="G004"
            ).exists()
        )


    # --------------------------------------------------
    # ORG UNIT API TESTS
    # --------------------------------------------------

    def create_org_unit(self, code, name):
        return self.client.post(
            "/v1/org/org-units/",
            {
                "code": code,
                "name": name,
                "is_active": True
            },
            format="json"
        )

    def test_org_unit_history(self):
        # Existing test code
        pass

    def test_create_org_unit(self):
        response = self.create_org_unit(
            "OU001",
            "Human Resources"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )

        self.assertTrue(
            OrgUnit.objects.filter(
                tenant=self.tenant1,
                code="OU001",
                name="Human Resources"
            ).exists()
        )

    def test_update_org_unit_effective_date(self):
        response = self.create_org_unit(
            "OU002",
            "Finance"
        )

        org_unit_id = response.data["id"]

        from datetime import date, timedelta

        effective_date = date.today() + timedelta(days=10)

        update_response = self.client.patch(
            f"/v1/org/org-units/{org_unit_id}/",
            {
                "name": "Finance Department",
                "effective_from": effective_date.isoformat()
            },
            format="json"
        )

        self.assertEqual(
            update_response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(
            update_response.data["version"]["name"],
            "Finance Department"
        )

    def test_org_unit_history(self):
        response = self.create_org_unit(
            "OU003",
            "Information Technology"
        )

        org_unit_id = response.data["id"]

        history_response = self.client.get(
            f"/v1/org/org-units/{org_unit_id}/history/"
        )

        self.assertEqual(
            history_response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(
            len(history_response.data),
            1
        )

    def test_org_unit_update_requires_effective_date(self):
        response = self.create_org_unit(
            "OU004",
            "Administration"
        )

        org_unit_id = response.data["id"]

        update_response = self.client.patch(
            f"/v1/org/org-units/{org_unit_id}/",
            {
                "name": "Updated Administration"
            },
            format="json"
        )

        self.assertEqual(
            update_response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.assertIn(
            "effective_from",
            update_response.data
        )

    def test_org_unit_cannot_be_its_own_parent(self):
        response = self.create_org_unit(
            "OU005",
            "Operations"
        )

        org_unit_id = response.data["id"]

        from datetime import date

        update_response = self.client.patch(
            f"/v1/org/org-units/{org_unit_id}/",
            {
                "parent_org_unit": org_unit_id,
                "effective_from": date.today().isoformat()
            },
            format="json"
        )

        self.assertEqual(
            update_response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.assertIn(
            "parent_org_unit",
            update_response.data
        )

    def test_org_unit_rejects_circular_hierarchy(self):
        from datetime import date

        parent_response = self.create_org_unit(
            "OU006",
            "Parent Department"
        )

        child_response = self.create_org_unit(
            "OU007",
            "Child Department"
        )

        parent_id = parent_response.data["id"]
        child_id = child_response.data["id"]

        # First, assign the parent to the child.
        first_update = self.client.patch(
            f"/v1/org/org-units/{child_id}/",
            {
                "parent_org_unit": parent_id,
                "effective_from": date.today().isoformat()
            },
            format="json"
        )

        self.assertEqual(
            first_update.status_code,
            status.HTTP_200_OK
        )

        # Now attempt to make the parent a child of its own child.
        second_update = self.client.patch(
            f"/v1/org/org-units/{parent_id}/",
            {
                "parent_org_unit": child_id,
                "effective_from": date.today().isoformat()
            },
            format="json"
        )

        self.assertEqual(
            second_update.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.assertIn(
            "parent_org_unit",
            second_update.data
        )

    def test_org_unit_allows_valid_parent_relationship(self):
        from datetime import date

        parent_response = self.create_org_unit(
            "OU008",
            "Technology"
        )

        child_response = self.create_org_unit(
            "OU009",
            "Software Development"
        )

        parent_id = parent_response.data["id"]
        child_id = child_response.data["id"]

        update_response = self.client.patch(
            f"/v1/org/org-units/{child_id}/",
            {
                "parent_org_unit": parent_id,
                "effective_from": date.today().isoformat()
            },
            format="json"
        )

        self.assertEqual(
            update_response.status_code,
            status.HTTP_200_OK
        )

