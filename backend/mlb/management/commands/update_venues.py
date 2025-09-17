# mlb/management/commands/update_venues.py
from django.core.management.base import BaseCommand
from django.utils import timezone
from mlb.models import Venue
from mlb.utils.api_helpers import fetch_api, h, GREEN, RED, RESET

class Command(BaseCommand):
    help = "Sincroniza Venues desde /api/v1/venues"

    def handle(self, *args, **kwargs):
        self.stdout.write(f"{GREEN}Iniciando actualización de Venues...{RESET}")
        try:
            data = fetch_api("/api/v1/venues")
        except Exception as e:
            self.stdout.write(f"{RED}Error: {e}{RESET}")
            return

        inserted, updated = 0, 0
        for rec in data.get("venues", []):
            vid = rec.get("id")
            if not vid:
                continue
            dh = h(rec)

            # Mapeo de campos de la API al modelo
            defaults = {
                "name": rec.get("name"),
                "link": rec.get("link"),
                "active": rec.get("active", True),
                "season": rec.get("season"),
                "data_hash": dh,
                "last_updated": timezone.now(),
                "data": rec
            }

            obj, created = Venue.objects.update_or_create(
                id=vid,
                defaults=defaults
            )

            if created:
                inserted += 1
            else:
                updated += 1

        self.stdout.write(f"{GREEN}Venues actualizados: {inserted} insertados, {updated} actualizados{RESET}")