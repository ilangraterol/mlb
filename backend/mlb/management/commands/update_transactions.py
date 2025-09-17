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
            self.stdout.write(f"{RED}Error: {e}{RESET}")
            return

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

                # ✅ Fallback de fecha: transactionDate o effectiveDate
                date_val = rec.get("transactionDate") or rec.get("effectiveDate")
                if date_val:
                    if len(date_val) == 10:  # YYYY-MM-DD
                        parsed = datetime.datetime.strptime(date_val, "%Y-%m-%d")
                    else:  # viene con hora
                        parsed = datetime.datetime.fromisoformat(date_val.replace("Z", "+00:00"))
                    try:
                        date_val = timezone.make_aware(parsed)
                    except Exception:
                        date_val = parsed
                else:
                    date_val = None

                # ✅ Person (puede venir como "person" o "player")
                pid = (
                    (rec.get("person") or {}).get("id")
                    or (rec.get("player") or {}).get("id")
                )
                person = Person.objects.filter(id=pid).first() if pid else None

                # ✅ Equipos (crear si no existen)
                from_team = None
                from_team_data = rec.get("fromTeam")
                if from_team_data and from_team_data.get("id"):
                    from_team, _ = Team.objects.get_or_create(
                        id=from_team_data["id"],
                        defaults={"name": from_team_data.get("name", "Por definir")}
                    )

                to_team = None
                to_team_data = rec.get("toTeam")
                if to_team_data and to_team_data.get("id"):
                    to_team, _ = Team.objects.get_or_create(
                        id=to_team_data["id"],
                        defaults={"name": to_team_data.get("name", "Por definir")}
                    )

                fields = dict(
                    type=rec.get("typeCode"),
                    date=date_val,
                    effective_date=rec.get("effectiveDate"),
                    resolution_date=rec.get("resolutionDate"),
                    person=person,          # 👈 opcional
                    from_team=from_team,    # 👈 puede ser None
                    to_team=to_team,        # 👈 se crea si no existe
                    description=rec.get("description", ""),
                    status=rec.get("status") or None,  # 👈 opcional
                    last_updated=timezone.now(),
                    data_hash=h(rec),
                    data=rec,
                )

                obj, created = Transaction.objects.update_or_create(id=tid, defaults=fields)
                if created:
                    ins += 1
                else:
                    upd += 1

            except Exception as e:
                self.stdout.write(f"{YELLOW}Error procesando transacción {rec.get('id')}: {e}{RESET}")
                err += 1

        self.stdout.write(
            f"{GREEN}Transactions OK: {ins} insertados, {upd} actualizados, {skipped} saltados, {err} errores{RESET}"
        )
        self.stdout.write(f"{GREEN}Sincronización completa finalizada ✅{RESET}")
