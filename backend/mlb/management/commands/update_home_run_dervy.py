from django.core.management.base import BaseCommand
from django.utils import timezone
from mlb.models import HomeRunDerby, Season, Venue, Person
from mlb.utils.api_helpers import fetch_api, h, GREEN, YELLOW, RED, RESET
import datetime

class Command(BaseCommand):
    help = "Sincroniza HomeRunDerby buscando el gamePk en el schedule All-Star"

    def add_arguments(self, parser):
        parser.add_argument("--season", type=int, default=datetime.date.today().year)

    def handle(self, *args, **opts):
        season = opts["season"]
        self.stdout.write(f"{GREEN}Iniciando Home Run Derby ({season})...{RESET}")

        # 1. Buscar en el schedule All-Star
        try:
            schedule = fetch_api(f"/api/v1/schedule?sportId=1&season={season}&gameType=A")
        except Exception as e:
            self.stdout.write(f"{RED}Error obteniendo schedule All-Star {season}: {e}{RESET}")
            return

        gamePk = None
        for dateblk in schedule.get("dates", []):
            for game in dateblk.get("games", []):
                desc = (game.get("description") or "").lower()
                game_title = (game.get("gameName") or "").lower()
                if "home run derby" in desc or "home run derby" in game_title:
                    gamePk = game.get("gamePk")
                    break
            if gamePk:
                break

        if not gamePk:
            self.stdout.write(f"{YELLOW}No se encontró Home Run Derby en el schedule {season}{RESET}")
            self.stdout.write(f"{GREEN}Sincronización completa finalizada ✅{RESET}")
            return

        # 2. Llamar al endpoint con el gamePk
        try:
            data = fetch_api(f"/api/v1/homeRunDerby/{gamePk}")
        except Exception as e:
            if "404" in str(e):
                self.stdout.write(f"{YELLOW}No hay datos de Derby disponibles para gamePk={gamePk}{RESET}")
                self.stdout.write(f"{GREEN}Sincronización completa finalizada ✅{RESET}")
                return
            else:
                self.stdout.write(f"{RED}Error obteniendo derby {gamePk}: {e}{RESET}")
                return

        records = data.get("homeRunDerby", [])
        total = len(records)

        ins, upd, skipped, err = 0, 0, 0, 0

        for idx, rec in enumerate(records, start=1):
            pct = (idx / total) * 100 if total else 0
            self.stdout.write(f"[{idx}/{total}] Derby {rec.get('id') or gamePk} - {pct:.1f}%")

            try:
                hid = rec.get("id") or gamePk
                season_obj = Season.objects.filter(season_id=str(season)).first()
                venue = Venue.objects.filter(id=(rec.get("venue") or {}).get("id")).first()
                batter = Person.objects.filter(id=(rec.get("batter") or {}).get("id")).first()
                pitcher = Person.objects.filter(id=(rec.get("pitcher") or {}).get("id")).first()

                fields = dict(
                    season=season_obj,
                    venue=venue,
                    date=rec.get("date"),
                    round=rec.get("round"),
                    batter=batter,
                    pitcher=pitcher,
                    home_runs=rec.get("homeRuns"),
                    score=rec.get("score"),
                    time_remaining=rec.get("timeRemaining"),
                    bonus_time=rec.get("bonusTime"),
                    last_updated=timezone.now(),
                    data_hash=h(rec),
                    data=rec,
                )

                obj, created = HomeRunDerby.objects.update_or_create(id=hid, defaults=fields)
                if created:
                    ins += 1
                else:
                    upd += 1

            except Exception as e:
                self.stdout.write(f"{YELLOW}Error procesando derby {rec.get('id')}: {e}{RESET}")
                err += 1

        self.stdout.write(
            f"{GREEN}HomeRunDerby OK: {ins} insertados, {upd} actualizados, {skipped} saltados, {err} errores{RESET}"
        )
        self.stdout.write(f"{GREEN}Sincronización completa finalizada ✅{RESET}")
