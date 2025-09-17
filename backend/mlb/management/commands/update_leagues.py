# mlb/management/commands/update_leagues.py
from django.core.management.base import BaseCommand
from django.utils import timezone
from mlb.models import League, Sport
from mlb.utils.api_helpers import fetch_api, h, GREEN, RED, RESET

class Command(BaseCommand):
    help = "Sincroniza Leagues desde /api/v1/league?sportId=1 (MLB) y MiLB (11) opcional"

    def add_arguments(self, parser):
        parser.add_argument("--sport-id", type=int, default=1, help="Sport ID (1 MLB, 11 MiLB, etc.)")

    def handle(self, *args, **opts):
        sport_id = opts["sport_id"]
        self.stdout.write(f"{GREEN}Iniciando Leagues (sportId={sport_id})...{RESET}")
        try:
            data = fetch_api(f"/api/v1/league?sportId={sport_id}")
        except Exception as e:
            self.stdout.write(f"{RED}Error: {e}{RESET}"); return

        inserted, updated = 0, 0
        for rec in data.get("leagues", []):
            lid = rec.get("id")
            if not lid: continue
            dh = h(rec)

            sport = None
            s_id = (rec.get("sport") or {}).get("id") or sport_id
            if s_id:
                sport = Sport.objects.filter(id=s_id).first()

            obj, created = League.objects.get_or_create(id=lid, defaults=dict(
                name=rec.get("name"),
                sport=sport,
                data_hash=dh,
                last_updated=timezone.now(),
                data=rec
            ))
            if created:
                inserted += 1
            else:
                if obj.data_hash != dh:
                    obj.name = rec.get("name")
                    obj.sport = sport
                    obj.data_hash = dh
                    obj.data = rec
                    obj.last_updated = timezone.now()
                    obj.save()
                    updated += 1

        self.stdout.write(f"{GREEN}Leagues OK: {inserted} insertados, {updated} actualizados{RESET}")
