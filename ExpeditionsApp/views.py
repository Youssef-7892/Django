from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from EntreprisesApp.mixins import ChargeurRequisMixin

from .forms import ExpeditionForm
from .models import Expedition


class ExpeditionListView(ListView):
    model = Expedition
    template_name = "expeditions/liste.html"
    context_object_name = "expeditions"

    def get_queryset(self):
        return (
            Expedition.objects.filter(statut="publiee")
            .select_related("entreprise")
            .order_by("-created_at")
        )


class ExpeditionDetailView(DetailView):
    model = Expedition
    template_name = "expeditions/detail.html"
    context_object_name = "expedition"
    slug_field = "reference"
    slug_url_kwarg = "reference"

    def get_queryset(self):
        return Expedition.objects.select_related("entreprise")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["offres"] = self.object.offres.select_related(
            "transporteur", "vehicule"
        ).order_by("-date_proposition")
        return context


class ExpeditionCreateView(ChargeurRequisMixin, CreateView):
    model = Expedition
    form_class = ExpeditionForm
    template_name = "expeditions/form.html"
    success_url = reverse_lazy("expeditions:liste")

    def form_valid(self, form):
        form.instance.entreprise = self.request.user.entreprise
        return super().form_valid(form)


class ExpeditionsDeMonEntrepriseMixin:
    def get_queryset(self):
        return Expedition.objects.filter(entreprise=self.request.user.entreprise)


class ExpeditionUpdateView(
    ChargeurRequisMixin, ExpeditionsDeMonEntrepriseMixin, UpdateView
):
    model = Expedition
    form_class = ExpeditionForm
    template_name = "expeditions/form.html"
    success_url = reverse_lazy("expeditions:liste")
    slug_field = "reference"
    slug_url_kwarg = "reference"


class ExpeditionDeleteView(
    ChargeurRequisMixin, ExpeditionsDeMonEntrepriseMixin, DeleteView
):
    model = Expedition
    template_name = "expeditions/confirm_delete.html"
    success_url = reverse_lazy("expeditions:liste")
    slug_field = "reference"
    slug_url_kwarg = "reference"
