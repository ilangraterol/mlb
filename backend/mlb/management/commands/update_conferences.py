# mlb/management/commands/update_conferences.py
from django.core.management.base import BaseCommand
from django.utils import timezone
from mlb.models import Conference, League, Sport
from mlb.utils.api_helpers import fetch_api, h, GREEN, RED, RESET

class Command(BaseCommand):
    help = "Sincroniza Conferences desde /api/v1/conferences"

    def handle(self, *args, **kwargs):
        self.stdout.write(f"{GREEN}Iniciando Conferences...{RESET}")
        try:
            data = fetch_api("/api/v1/conferences")
        except Exception as e:
            self.stdout.write(f"{RED}Error: {e}{RESET}"); return

        inserted, updated = 0, 0
        for rec in data.get("conferences", []):
            cid = rec.get("id")
            if not cid: continue
            dh = h(rec)

            league = None
            lid = (rec.get("league") or {}).get("id")
            if lid:
                league = League.objects.filter(id=lid).first()

            sport = None
            sid = (rec.get("sport") or {}).get("id")
            if sid:
                sport = Sport.objects.filter(id=sid).first()

            obj, created = Conference.objects.get_or_create(id=cid, defaults=dict(
                name=rec.get("name"),
                abbreviation=rec.get("abbreviation"),
                has_wildcard=rec.get("hasWildcard", False),
                name_short=rec.get("nameShort"),
                league=league,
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
                    obj.abbreviation = rec.get("abbreviation")
                    obj.has_wildcard = rec.get("hasWildcard", False)
                    obj.name_short = rec.get("nameShort")
                    obj.league = league
                    obj.sport = sport
                    obj.data_hash = dh
                    obj.data = rec
                    obj.last_updated = timezone.now()
                    obj.save()
                    updated += 1

        self.stdout.write(f"{GREEN}Conferences OK: {inserted} insertados, {updated} actualizados{RESET}")
