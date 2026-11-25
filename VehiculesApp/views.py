from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from EntreprisesApp.mixins import TransporteurRequisMixin

from .forms import VehiculeForm
from .models import Vehicule


class VehiculesDeMonEntrepriseMixin:
    def get_queryset(self):
        return Vehicule.objects.filter(entreprise=self.request.user.entreprise)


class VehiculeCreateView(TransporteurRequisMixin, CreateView):
    model = Vehicule
    form_class = VehiculeForm
    template_name = "vehicules_form.html"
    success_url = reverse_lazy("vehicules:list")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page_title"] = "Modifier le véhicule" if self.object else "Ajouter un véhicule"
        return context

    def form_valid(self, form):
        form.instance.entreprise = self.request.user.entreprise
        return super().form_valid(form)


class VehiculeUpdateView(
    TransporteurRequisMixin, VehiculesDeMonEntrepriseMixin, UpdateView
):
    model = Vehicule
    form_class = VehiculeForm
    template_name = "vehicules_form.html"
    success_url = reverse_lazy("vehicules:list")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page_title"] = "Modifier le véhicule"
        return context


class VehiculeDeleteView(
    TransporteurRequisMixin, VehiculesDeMonEntrepriseMixin, DeleteView
):
    model = Vehicule
    template_name = "vehicules_confirm_delete.html"
    success_url = reverse_lazy("vehicules:list")


class VehiculeDetailView(DetailView):
    model = Vehicule
    template_name = "vehicules_detail.html"
    context_object_name = "vehicule"
    queryset = Vehicule.objects.select_related("entreprise")


class ListVehiculeView(ListView):
    model = Vehicule
    template_name = "vehicules_list.html"
    context_object_name = "vehicules"

    def get_queryset(self):
        queryset = Vehicule.objects.select_related("entreprise").order_by("-created_at")
        entreprise = getattr(self.request.user, "entreprise", None)
        if entreprise and entreprise.type_entreprise == "transporteur":
            return queryset.filter(entreprise=entreprise)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["total_vehicules"] = self.object_list.count()
        context["vehicules_disponibles"] = self.object_list.filter(disponible=True).count()
        context["capacite_totale"] = sum(
            vehicule.capacite_kg for vehicule in self.object_list
        )
        return context
