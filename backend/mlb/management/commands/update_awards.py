from django.core.management.base import BaseCommand
from django.utils import timezone
from mlb.models import Award, Sport
from mlb.utils.api_helpers import fetch_api, h, GREEN, YELLOW, RED, RESET

class Command(BaseCommand):
    help = "Sincroniza Awards desde /api/v1/awards"

    def handle(self, *args, **opts):
        self.stdout.write(f"{GREEN}Iniciando actualización de Awards...{RESET}")

        try:
            data = fetch_api("/api/v1/awards")
        except Exception as e:
            self.stdout.write(f"{RED}Error: {e}{RESET}"); return

        records = data.get("awards", [])
        total = len(records)

        ins, upd, skipped, err = 0, 0, 0, 0

        for idx, rec in enumerate(records, start=1):
            pct = (idx / total) * 100
            self.stdout.write(f"[{idx}/{total}] Award {rec.get('name')} - {pct:.1f}%")

            try:
                aid = rec.get("id")
                if not aid:
                    skipped += 1
                    continue

                sport = Sport.objects.filter(id=(rec.get("sport") or {}).get("id")).first()

                fields = dict(
                    name=rec.get("name"),
                    description=rec.get("description"),
                    sport=sport,
                    last_updated=timezone.now(),
                    data_hash=h(rec),
                    data=rec,
                )

                obj, created = Award.objects.update_or_create(id=aid, defaults=fields)
                if created: ins += 1
                else: upd += 1

            except Exception as e:
                self.stdout.write(f"{YELLOW}Error procesando award: {e}{RESET}")
                err += 1

        self.stdout.write(f"{GREEN}Awards OK: {ins} insertados, {upd} actualizados, {skipped} saltados, {err} errores{RESET}")
        self.stdout.write(f"{GREEN}Sincronización completa finalizada ✅{RESET}")
