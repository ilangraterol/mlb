# mlb/management/commands/update_positions.py
from django.core.management.base import BaseCommand
from django.utils import timezone
from mlb.models import Position
from mlb.utils.api_helpers import fetch_api, h, GREEN, RED, RESET

class Command(BaseCommand):
    help = "Sincroniza Positions desde /api/v1/positions"

    def handle(self, *args, **kwargs):
        self.stdout.write(f"{GREEN}Iniciando actualización de Posiciones...{RESET}")
        try:
            data = fetch_api("/api/v1/positions")
        except Exception as e:
            self.stdout.write(f"{RED}Error: {e}{RESET}")
            return

        inserted, updated = 0, 0
        for rec in data:
            code = rec.get("code")
            if not code:
                continue
            
            dh = h(rec)
            
            # Mapeo de campos de la API al modelo
            defaults = {
                "name": rec.get("fullName"),
                "type": rec.get("type"),
                "abbreviation": rec.get("abbrev"),
                "formal_name": rec.get("formalName"),
                "display_name": rec.get("displayName"),
                "short_name": rec.get("shortName"),
                "is_pitcher": rec.get("pitcher", False),
                "is_fielder": rec.get("fielder", False),
                "is_outfield": rec.get("outfield", False),
                "is_game_position": rec.get("gamePosition", False),
                "data_hash": dh,
                "last_updated": timezone.now(),
                "data": rec
            }
            
            obj, created = Position.objects.update_or_create(
                code=code,
                defaults=defaults
            )
            
            if created:
                inserted += 1
            else:
                updated += 1

        self.stdout.write(f"{GREEN}Posiciones actualizadas: {inserted} insertadas, {updated} actualizadas{RESET}")