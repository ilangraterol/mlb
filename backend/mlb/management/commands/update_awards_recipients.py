from django.core.management.base import BaseCommand
from django.utils import timezone
from mlb.models import AwardRecipient, Award, Person, Team
from mlb.utils.api_helpers import fetch_api, h, GREEN, YELLOW, RED, RESET
import datetime

class Command(BaseCommand):
    help = "Sincroniza AwardRecipients desde /api/v1/awards/{awardId}/recipients?season=YYYY"

    def add_arguments(self, parser):
        parser.add_argument("--season", type=int, default=None, help="Año de la temporada (default: año actual)")

    def handle(self, *args, **opts):
        # Si no se pasa --season, usar el año actual
        season = opts.get("season") or datetime.date.today().year
        awards = Award.objects.all()
        total = awards.count()

        ins, upd, skipped, err = 0, 0, 0, 0
        self.stdout.write(f"{GREEN}Iniciando actualización de AwardRecipients {season}...{RESET}")

        for idx, award in enumerate(awards, start=1):
            pct = (idx / total) * 100 if total else 0
            self.stdout.write(f"[{idx}/{total}] {award.name} - {pct:.1f}%")

            try:
                data = fetch_api(f"/api/v1/awards/{award.id}/recipients?season={season}")
            except Exception as e:
                self.stdout.write(f"{YELLOW}Error {award.id}: {e}{RESET}")
                err += 1
                continue

            for rec in data.get("awards", []):
                for r in rec.get("recipients", []):
                    rid = (r.get("player") or {}).get("id") or (r.get("person") or {}).get("id")
                    if not rid:
                        skipped += 1
                        continue

                    person = Person.objects.filter(id=rid).first()
                    team = Team.objects.filter(id=(r.get("team") or {}).get("id")).first()

                    fields = dict(
                        award=award,
                        person=person,
                        team=team,
                        notes=r.get("note", ""),
                        votes=r.get("votes"),
                        last_updated=timezone.now(),
                        data_hash=h(r),
                        data=r,
                    )

                    obj, created = AwardRecipient.objects.update_or_create(
                        id=r.get("id") or (award.id * 1000 + rid),
                        defaults=fields
                    )
                    if created: ins += 1
                    else: upd += 1

        self.stdout.write(
            f"{GREEN}AwardRecipients OK: {ins} insertados, {upd} actualizados, {skipped} saltados, {err} errores{RESET}"
        )
        self.stdout.write(f"{GREEN}Sincronización completa finalizada ✅{RESET}")
