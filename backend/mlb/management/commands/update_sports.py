# mlb/management/commands/update_sports.py
from django.core.management.base import BaseCommand
from django.utils import timezone
from mlb.models import Sport
from mlb.utils.api_helpers import fetch_api, h, GREEN, RED, RESET

class Command(BaseCommand):
    help = "Sincroniza Sports desde /api/v1/sports"

    def handle(self, *args, **kwargs):
        self.stdout.write(f"{GREEN}Iniciando Sports...{RESET}")
        try:
            data = fetch_api("/api/v1/sports")
        except Exception as e:
            self.stdout.write(f"{RED}Error: {e}{RESET}"); return

        inserted, updated = 0, 0
        for rec in data.get("sports", []):
            sid = rec.get("id")
            if not sid: continue
            dh = h(rec)
            obj, created = Sport.objects.get_or_create(id=sid, defaults=dict(
                name=rec.get("name"),
                code=rec.get("code"),
                data_hash=dh,
                last_updated=timezone.now(),
                data=rec
            ))
            if created:
                inserted += 1
            else:
                if obj.data_hash != dh:
                    obj.name = rec.get("name")
                    obj.code = rec.get("code")
                    obj.data_hash = dh
                    obj.data = rec
                    obj.last_updated = timezone.now()
                    obj.save()
                    updated += 1

        self.stdout.write(f"{GREEN}Sports OK: {inserted} insertados, {updated} actualizados{RESET}")
