from django.core.exceptions import ObjectDoesNotExist
from rest_framework.permissions import SAFE_METHODS, BasePermission


def get_user_company(user):
    try:
        return user.entreprise
    except (AttributeError, ObjectDoesNotExist):
        return None


def is_api_administrator(user):
    return user.is_authenticated and user.role == "administrateur"


class CompanyRolePermission(BasePermission):
    owner_field = None
    company_type = None

    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        if request.method in SAFE_METHODS:
            return True
        if request.method == "POST":
            company = get_user_company(request.user)
            return (
                company is not None
                and request.user.role == self.company_type
                and company.type_entreprise == self.company_type
            )
        return True

    def has_object_permission(self, request, view, obj):
        if request.method in SAFE_METHODS:
            return True
        if is_api_administrator(request.user):
            return True
        company = get_user_company(request.user)
        return (
            company is not None
            and request.user.role == self.company_type
            and company.type_entreprise == self.company_type
            and getattr(obj, f"{self.owner_field}_id", None) == company.pk
        )


class ExpeditionPermission(CompanyRolePermission):
    owner_field = "entreprise"
    company_type = "chargeur"


class VehiculePermission(CompanyRolePermission):
    owner_field = "entreprise"
    company_type = "transporteur"


class OffrePermission(CompanyRolePermission):
    owner_field = "transporteur"
    company_type = "transporteur"
