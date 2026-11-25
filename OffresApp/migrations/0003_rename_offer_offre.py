from decimal import Decimal

from django.core.validators import MinValueValidator
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("ExpeditionsApp", "0003_rename_ville_arrive_expedition_ville_arrivee_and_more"),
        ("OffresApp", "0002_offer_delete_offre"),
        ("VehiculesApp", "0003_alter_vehicule_type_vehicule"),
    ]

    operations = [
        migrations.RenameModel(
            old_name="Offer",
            new_name="Offre",
        ),
        migrations.AlterField(
            model_name="offre",
            name="prix",
            field=models.DecimalField(
                decimal_places=2,
                max_digits=10,
                validators=[
                    MinValueValidator(
                        Decimal("0.01"),
                        "Le prix doit être supérieur à 0.",
                    )
                ],
            ),
        ),
        migrations.AlterField(
            model_name="offre",
            name="statut",
            field=models.CharField(
                choices=[
                    ("proposee", "proposee"),
                    ("acceptee", "acceptee"),
                    ("refusee", "refusee"),
                    ("retiree", "retiree"),
                ],
                default="proposee",
                max_length=10,
            ),
        ),
    ]
