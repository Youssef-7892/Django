from django.shortcuts import render
from django.views.generic import CreateView, ListView
from .models import Vehicule
from django.urls import reverse_lazy


class VehiculeCreateView(CreateView):
    model = Vehicule
    template_name = 'vehicules_form.html'
    fields = '__all__'
    success_url = reverse_lazy('vehicules:list')


class ListVehiculeView(ListView):
    model = Vehicule
    template_name = 'vehicules_list.html'
    context_object_name = 'vehicules'

    def get_queryset(self):
        return Vehicule.objects.select_related('entreprise').order_by('-created_at')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['total_vehicules'] = self.object_list.count()
        context['vehicules_disponibles'] = self.object_list.filter(disponible=True).count()
        context['capacite_totale'] = sum(
            vehicule.capacite_kg for vehicule in self.object_list
        )
        return context
