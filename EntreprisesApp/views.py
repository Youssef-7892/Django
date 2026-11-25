from django.contrib.auth import login
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.urls import reverse_lazy
from django.views.generic import CreateView, DetailView, ListView, UpdateView

from .forms import EntrepriseForm, EntrepriseUpdateForm, InscriptionForm
from .models import Entreprise


class InscriptionView(CreateView):
    form_class = InscriptionForm
    template_name = "registration/inscription.html"
    success_url = reverse_lazy("entreprises:ajouter")

    def form_valid(self, form):
        response = super().form_valid(form)
        login(self.request, self.object)
        return response


class EntrepriseListView(ListView):
    model = Entreprise
    template_name = "entreprises/liste.html"
    context_object_name = "entreprises"
    queryset = Entreprise.objects.select_related("gerant").order_by("raison_social")


class EntrepriseDetailView(DetailView):
    model = Entreprise
    template_name = "entreprises/detail.html"
    context_object_name = "entreprise"
    queryset = (
        Entreprise.objects.select_related("gerant")
        .prefetch_related("vehicules", "expeditions")
    )


class EntrepriseCreateView(LoginRequiredMixin, UserPassesTestMixin, CreateView):
    model = Entreprise
    form_class = EntrepriseForm
    template_name = "entreprises/form.html"
    success_url = reverse_lazy("expeditions:liste")

    def test_func(self):
        return not hasattr(self.request.user, "entreprise")

    def form_valid(self, form):
        form.instance.gerant = self.request.user
        self.request.user.role = form.cleaned_data["type_entreprise"]
        self.request.user.save(update_fields=("role", "updated_at"))
        return super().form_valid(form)


class EntrepriseUpdateView(LoginRequiredMixin, UpdateView):
    model = Entreprise
    form_class = EntrepriseUpdateForm
    template_name = "entreprises/form.html"
    success_url = reverse_lazy("entreprises:liste")

    def get_queryset(self):
        return Entreprise.objects.filter(gerant=self.request.user)
