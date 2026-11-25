from django.contrib import messages
from django.core.exceptions import ValidationError
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse, reverse_lazy
from django.views import View
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from EntreprisesApp.mixins import ChargeurRequisMixin, TransporteurRequisMixin
from ExpeditionsApp.models import Expedition

from .forms import OffreForm
from .models import Offre


class OffreListView(ListView):
    model = Offre
    template_name = "offres/liste.html"
    context_object_name = "offres"
    queryset = Offre.objects.select_related(
        "expedition", "transporteur", "vehicule"
    ).order_by("-date_proposition")


class OffreDetailView(DetailView):
    model = Offre
    template_name = "offres/detail.html"
    context_object_name = "offre"
    queryset = Offre.objects.select_related(
        "expedition", "transporteur", "vehicule"
    )


class OffreCreateView(TransporteurRequisMixin, CreateView):
    model = Offre
    form_class = OffreForm
    template_name = "offres/form.html"

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["transporteur"] = self.request.user.entreprise
        return kwargs

    def get_initial(self):
        initial = super().get_initial()
        expedition_id = self.request.GET.get("expedition")
        if expedition_id:
            initial["expedition"] = expedition_id
        return initial

    def form_valid(self, form):
        try:
            return super().form_valid(form)
        except ValidationError as error:
            form.add_error(None, error.messages)
            return self.form_invalid(form)

    def get_success_url(self):
        return reverse(
            "expeditions:detail",
            kwargs={"reference": self.object.expedition.reference},
        )


class OffresDeMonEntrepriseMixin:
    def get_queryset(self):
        return Offre.objects.filter(transporteur=self.request.user.entreprise)


class OffreUpdateView(
    TransporteurRequisMixin, OffresDeMonEntrepriseMixin, UpdateView
):
    model = Offre
    form_class = OffreForm
    template_name = "offres/form.html"
    success_url = reverse_lazy("offres:liste")

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["transporteur"] = self.request.user.entreprise
        return kwargs

    def get_queryset(self):
        return super().get_queryset().filter(statut="proposee")


class OffreDeleteView(
    TransporteurRequisMixin, OffresDeMonEntrepriseMixin, DeleteView
):
    model = Offre
    template_name = "offres/confirm_delete.html"
    success_url = reverse_lazy("offres:liste")

    def get_queryset(self):
        return super().get_queryset().filter(statut="proposee")


class OffreAccepterView(ChargeurRequisMixin, View):
    http_method_names = ["post"]

    def post(self, request, pk):
        offre = get_object_or_404(
            Offre.objects.select_related("expedition"),
            pk=pk,
            statut="proposee",
            expedition__entreprise=request.user.entreprise,
        )
        offre.statut = "acceptee"
        try:
            offre.save()
        except ValidationError as error:
            messages.error(request, " ".join(error.messages))
        else:
            messages.success(request, "L'offre a été acceptée.")
        return redirect(
            "expeditions:detail",
            reference=offre.expedition.reference,
        )
