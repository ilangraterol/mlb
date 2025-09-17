from django.core.management.base import BaseCommand
from django.utils import timezone
from mlb.models import DraftPick, Draft, Person, Team
from mlb.utils.api_helpers import fetch_api, h, GREEN, YELLOW, RED, RESET
import datetime

class Command(BaseCommand):
    help = "Sincroniza DraftPicks desde /api/v1/draft/{year}"

    def add_arguments(self, parser):
        parser.add_argument("--year", type=int, default=datetime.date.today().year)

    def handle(self, *args, **opts):
        year = opts["year"]
        self.stdout.write(f"{GREEN}Iniciando Draft Picks {year}...{RESET}")

        try:
            data = fetch_api(f"/api/v1/draft/{year}")
        except Exception as e:
            self.stdout.write(f"{RED}Error: {e}{RESET}"); return

        records = data.get("picks", [])
        total = len(records)

        ins, upd, skipped, err = 0, 0, 0, 0

        for idx, rec in enumerate(records, start=1):
            pct = (idx / total) * 100 if total else 0
            self.stdout.write(f"[{idx}/{total}] Pick {rec.get('pickNumber')} - {pct:.1f}%")

            try:
                pid = rec.get("id")
                if not pid:
                    skipped += 1
                    continue

                draft = Draft.objects.filter(id=(rec.get("draft") or {}).get("id")).first()
                person = Person.objects.filter(id=(rec.get("player") or {}).get("id")).first()
                team = Team.objects.filter(id=(rec.get("team") or {}).get("id")).first()

                fields = dict(
                    draft=draft,
                    person=person,
                    team=team,
                    round=rec.get("round"),
                    pick_number=rec.get("pickNumber"),
                    rank=rec.get("rank"),
                    scouting_report=rec.get("scoutingReport", ""),
                    signing_bonus=rec.get("signingBonus"),
                    school=rec.get("school"),
                    state=rec.get("state"),
                    country=rec.get("country"),
                    last_updated=timezone.now(),
                    data_hash=h(rec),
                    data=rec,
                )

                obj, created = DraftPick.objects.update_or_create(id=pid, defaults=fields)
                if created: ins += 1
                else: upd += 1

            except Exception as e:
                self.stdout.write(f"{YELLOW}Error procesando pick {rec.get('id')}: {e}{RESET}")
                err += 1

        self.stdout.write(f"{GREEN}Draft Picks OK: {ins} insertados, {upd} actualizados, {skipped} saltados, {err} errores{RESET}")
        self.stdout.write(f"{GREEN}Sincronización completa finalizada ✅{RESET}")
