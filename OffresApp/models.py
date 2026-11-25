from django.apps import apps
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models, transaction
from decimal import Decimal

PLAGES_POIDS_PAR_TYPE_VEHICULE = {
    'camionnette': (Decimal(0), Decimal(1500)),
    'fourgon': (Decimal(1500), Decimal(3500)),
    'camion_porteur': (Decimal(3500), Decimal(19000)),
    'semi_remorque': (Decimal(19000), Decimal(26000)),
}

# Create your models here.
class Offre(models.Model):
    date_proposition=models.DateField(auto_now_add=True)
    delai_jours=models.PositiveIntegerField(validators=[MinValueValidator(1, "Le délai doit être supérieur à 0 jour.")])
    prix=models.DecimalField(max_digits=10,decimal_places=2,validators=[MinValueValidator(Decimal('0.01'), "Le prix doit être supérieur à 0.")])
    statut=models.CharField(max_length=10, choices=[
        ('proposee','proposee'),
         ('acceptee','acceptee'),
          ('refusee','refusee'),
           ('retiree','retiree')
    ],default='proposee')
    created_at=models.DateTimeField(auto_now_add=True)
    updated_at=models.DateTimeField(auto_now=True)
    expedition=models.ForeignKey('ExpeditionsApp.Expedition',on_delete=models.CASCADE,related_name='offres')
    vehicule=models.ForeignKey('VehiculesApp.Vehicule',on_delete=models.CASCADE,related_name='offres')
    transporteur=models.ForeignKey('EntreprisesApp.Entreprise',on_delete=models.CASCADE,related_name='offres')
    
    def __str__(self):
        return f"Offre de {self.transporteur.raison_social} sur {self.expedition.reference}"

    def clean(self):
        super().clean()

        
        if self.transporteur_id and self.transporteur.type_entreprise != 'transporteur':
            raise ValidationError({
                'transporteur': "Une offre ne peut être créée que par une entreprise de type transporteur."
            })

        
        if self.vehicule_id and self.transporteur_id and self.vehicule.entreprise_id != self.transporteur_id:
            raise ValidationError({
                'vehicule': "Le véhicule doit appartenir à l'entreprise transporteur de l'offre."
            })

        
        if self.pk is None and self.statut != 'proposee':
            raise ValidationError({
                'statut': "Une nouvelle offre doit être proposée avant de pouvoir être acceptée."
            })

        if self.pk is None and self.expedition_id and self.expedition.statut != 'publiee':
            raise ValidationError({
                'expedition': "Cette expédition ne peut plus recevoir de nouvelles offres (statut différent de 'publiee')."
            })

        
        if self.statut == 'proposee' and self.transporteur_id and self.expedition_id:
            duplicate_exists = Offre.objects.filter(
                transporteur_id=self.transporteur_id,
                expedition_id=self.expedition_id,
                statut='proposee',
            ).exclude(pk=self.pk).exists()
            if duplicate_exists:
                raise ValidationError({
                    'statut': "Cette entreprise a déjà une offre 'proposee' active sur cette expédition."
                })

        
        if self.statut == 'proposee' and self.vehicule_id and not self.vehicule.disponible:
            raise ValidationError({
                'vehicule': "Ce véhicule n'est pas disponible et ne peut pas être proposé sur une nouvelle offre."
            })

        
        if self.vehicule_id and self.expedition_id:
            plage = PLAGES_POIDS_PAR_TYPE_VEHICULE.get(self.vehicule.type_vehicule)
            poids_kg = self.expedition.poids_kg
            if plage and not (plage[0] < poids_kg <= plage[1]):
                raise ValidationError({
                    'vehicule': (
                        f"Le type de véhicule '{self.vehicule.type_vehicule}' n'est pas adapté "
                        f"au poids de l'expédition ({poids_kg} kg)."
                    )
                })
            if poids_kg > self.vehicule.capacite_kg:
                raise ValidationError({
                    'vehicule': "La capacité du véhicule est insuffisante pour cette expédition."
                })

    def save(self, *args, **kwargs):
        self.full_clean()
        previous_statut = None
        if self.pk:
            previous_statut = Offre.objects.filter(pk=self.pk).values_list('statut', flat=True).first()

        with transaction.atomic():
            super().save(*args, **kwargs)
            if self.statut == 'acceptee' and previous_statut != 'acceptee':
                self._appliquer_cascade_acceptation()

    def _appliquer_cascade_acceptation(self):
        Expedition = apps.get_model('ExpeditionsApp', 'Expedition')
        expedition = Expedition.objects.get(pk=self.expedition_id)
        expedition.statut = 'attribuee'
        expedition.save()

        self.vehicule.disponible = False
        self.vehicule.save()

        autres_offres = Offre.objects.filter(
            expedition_id=self.expedition_id,
            statut='proposee',
        ).exclude(pk=self.pk)
        for offre in autres_offres:
            offre.statut = 'refusee'
            offre.save()