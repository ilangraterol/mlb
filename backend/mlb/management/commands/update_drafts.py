from django.core.management.base import BaseCommand
from django.utils import timezone
from mlb.models import Draft
from mlb.utils.api_helpers import fetch_api, h, GREEN, YELLOW, RED, RESET
import datetime

class Command(BaseCommand):
    help = "Sincroniza Drafts desde /api/v1/draft/{year}"

    def add_arguments(self, parser):
        parser.add_argument("--year", type=int, default=datetime.date.today().year)

    def handle(self, *args, **opts):
        year = opts["year"]
        self.stdout.write(f"{GREEN}Iniciando Draft {year}...{RESET}")

        try:
            data = fetch_api(f"/api/v1/draft/{year}")
        except Exception as e:
            self.stdout.write(f"{RED}Error: {e}{RESET}")
            return

        drafts = data.get("drafts", [])
        if not isinstance(drafts, list):
            self.stdout.write(f"{YELLOW}Respuesta inesperada en /draft/{year}, no hay drafts{RESET}")
            self.stdout.write(f"{GREEN}Sincronización completa finalizada ✅{RESET}")
            return

        total = len(drafts)
        ins, upd, skipped, err = 0, 0, 0, 0

        for idx, rec in enumerate(drafts, start=1):
            pct = (idx / total) * 100 if total else 0
            self.stdout.write(f"[{idx}/{total}] Draft {rec.get('id')} - {pct:.1f}%")

            try:
                did = rec.get("id")
                if not did:
                    skipped += 1
                    continue

                fields = dict(
                    year=rec.get("year"),
                    round_number=rec.get("round"),
                    pick_number=rec.get("pickNumber"),
                    draft_type=rec.get("draftType"),
                    description=rec.get("name") or rec.get("description", ""),
                    is_competitive_balance_pick=rec.get("isCompetitiveBalancePick", False),
                    is_prospect_list_pick=rec.get("isProspectListPick", False),
                    last_updated=timezone.now(),
                    data_hash=h(rec),
                    data=rec,
                )

                obj, created = Draft.objects.update_or_create(id=did, defaults=fields)
                if created:
                    ins += 1
                else:
                    upd += 1

            except Exception as e:
                self.stdout.write(f"{YELLOW}Error procesando draft {rec}: {e}{RESET}")
                err += 1

        self.stdout.write(
            f"{GREEN}Drafts OK: {ins} insertados, {upd} actualizados, {skipped} saltados, {err} errores{RESET}"
        )
        self.stdout.write(f"{GREEN}Sincronización completa finalizada ✅{RESET}")
