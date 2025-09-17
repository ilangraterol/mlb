from django.core.management.base import BaseCommand
from django.utils import timezone
from mlb.models import Transaction, Person, Team
from mlb.utils.api_helpers import fetch_api, h, GREEN, YELLOW, RED, RESET
import datetime

class Command(BaseCommand):
    help = "Sincroniza Transactions desde /api/v1/transactions"

    def add_arguments(self, parser):
        parser.add_argument("--date", type=str, default=datetime.date.today().isoformat())
        parser.add_argument("--team-id", type=int, help="Opcional")

    def handle(self, *args, **opts):
        date = opts["date"]
        team_id = opts.get("team_id")
        url = f"/api/v1/transactions?date={date}"
        if team_id:
            url += f"&teamId={team_id}"

        self.stdout.write(f"{GREEN}Iniciando actualización de Transactions ({date})...{RESET}")

        try:
            data = fetch_api(url)
        except Exception as e:
            self.stdout.write(f"{RED}Error: {e}{RESET}"); return

        records = data.get("transactions", [])
        total = len(records)

        ins, upd, skipped, err = 0, 0, 0, 0

        for idx, rec in enumerate(records, start=1):
            pct = (idx / total) * 100 if total else 0
            self.stdout.write(f"[{idx}/{total}] Transaction {rec.get('id')} - {pct:.1f}%")

            try:
                tid = rec.get("id")
                if not tid:
                    skipped += 1
                    continue

                person = Person.objects.filter(id=(rec.get("player") or {}).get("id")).first()
                from_team = Team.objects.filter(id=(rec.get("fromTeam") or {}).get("id")).first()
                to_team = Team.objects.filter(id=(rec.get("toTeam") or {}).get("id")).first()

                fields = dict(
                    type=rec.get("typeCode"),
                    date=rec.get("transactionDate"),
                    effective_date=rec.get("effectiveDate"),
                    resolution_date=rec.get("resolutionDate"),
                    person=person,
                    from_team=from_team,
                    to_team=to_team,
                    description=rec.get("description", ""),
                    status=rec.get("status", ""),
                    last_updated=timezone.now(),
                    data_hash=h(rec),
                    data=rec,
                )

                obj, created = Transaction.objects.update_or_create(id=tid, defaults=fields)
                if created: ins += 1
                else: upd += 1

            except Exception as e:
                self.stdout.write(f"{YELLOW}Error procesando transacción {rec.get('id')}: {e}{RESET}")
                err += 1

        self.stdout.write(f"{GREEN}Transactions OK: {ins} insertados, {upd} actualizados, {skipped} saltados, {err} errores{RESET}")
        self.stdout.write(f"{GREEN}Sincronización completa finalizada ✅{RESET}")
