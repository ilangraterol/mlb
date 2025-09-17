from django.core.management.base import BaseCommand
from django.utils import timezone
from mlb.models import Standing, Team, Season, Division
from mlb.utils.api_helpers import fetch_api, h, GREEN, YELLOW, RED, RESET
import datetime

class Command(BaseCommand):
    help = "Sincroniza Standings desde /api/v1/standings?season=YYYY"

    def add_arguments(self, parser):
        parser.add_argument("--season", type=int, default=datetime.date.today().year)
        parser.add_argument("--league-id", type=int, default=103)  # AL=103, NL=104

    def handle(self, *args, **opts):
        season = opts["season"]
        league_id = opts["league_id"]

        self.stdout.write(f"{GREEN}Iniciando Standings {season} (leagueId={league_id})...{RESET}")

        try:
            data = fetch_api(f"/api/v1/standings?leagueId={league_id}&season={season}")
        except Exception as e:
            self.stdout.write(f"{RED}Error: {e}{RESET}"); return

        records = []
        for rec in data.get("records", []):
            records.extend(rec.get("teamRecords", []))

        total = len(records)
        ins, upd, skipped, err = 0, 0, 0, 0

        for idx, rec in enumerate(records, start=1):
            pct = (idx / total) * 100 if total else 0
            self.stdout.write(f"[{idx}/{total}] Standing {rec.get('team',{}).get('name')} - {pct:.1f}%")

            try:
                tid = (rec.get("team") or {}).get("id")
                if not tid:
                    skipped += 1
                    continue

                team = Team.objects.filter(id=tid).first()
                division = Division.objects.filter(id=(rec.get("division") or {}).get("id")).first()
                season_obj = Season.objects.filter(season_id=str(season)).first()

                fields = dict(
                    team=team,
                    season=season_obj,
                    division=division,
                    rank=rec.get("divisionRank"),
                    games_played=rec.get("gamesPlayed"),
                    wins=rec.get("wins"),
                    losses=rec.get("losses"),
                    pct=rec.get("winningPercentage"),
                    games_back=rec.get("gamesBack"),
                    wild_card_games_back=rec.get("wildCardGamesBack"),
                    last_ten=rec.get("lastTen"),
                    streak=rec.get("streak", {}).get("streakCode"),
                    runs_scored=rec.get("runsScored"),
                    runs_allowed=rec.get("runsAllowed"),
                    run_differential=rec.get("runDifferential"),
                    home_wins=rec.get("records", {}).get("home", {}).get("wins"),
                    home_losses=rec.get("records", {}).get("home", {}).get("losses"),
                    away_wins=rec.get("records", {}).get("away", {}).get("wins"),
                    away_losses=rec.get("records", {}).get("away", {}).get("losses"),
                    extra_inning_wins=rec.get("records", {}).get("extraInning", {}).get("wins"),
                    extra_inning_losses=rec.get("records", {}).get("extraInning", {}).get("losses"),
                    one_run_wins=rec.get("records", {}).get("oneRun", {}).get("wins"),
                    one_run_losses=rec.get("records", {}).get("oneRun", {}).get("losses"),
                    day_wins=rec.get("records", {}).get("day", {}).get("wins"),
                    day_losses=rec.get("records", {}).get("day", {}).get("losses"),
                    night_wins=rec.get("records", {}).get("night", {}).get("wins"),
                    night_losses=rec.get("records", {}).get("night", {}).get("losses"),
                    grass_wins=rec.get("records", {}).get("grass", {}).get("wins"),
                    grass_losses=rec.get("records", {}).get("grass", {}).get("losses"),
                    turf_wins=rec.get("records", {}).get("turf", {}).get("wins"),
                    turf_losses=rec.get("records", {}).get("turf", {}).get("losses"),
                    division_wins=rec.get("records", {}).get("division", {}).get("wins"),
                    division_losses=rec.get("records", {}).get("division", {}).get("losses"),
                    league_wins=rec.get("records", {}).get("league", {}).get("wins"),
                    league_losses=rec.get("records", {}).get("league", {}).get("losses"),
                    interleague_wins=rec.get("records", {}).get("interleague", {}).get("wins"),
                    interleague_losses=rec.get("records", {}).get("interleague", {}).get("losses"),
                    last_updated=timezone.now(),
                    data_hash=h(rec),
                    data=rec,
                )

                obj, created = Standing.objects.update_or_create(
                    team=team, season=season_obj, division=division, defaults=fields
                )
                if created: ins += 1
                else: upd += 1

            except Exception as e:
                self.stdout.write(f"{YELLOW}Error procesando standing: {e}{RESET}")
                err += 1

        self.stdout.write(f"{GREEN}Standings OK: {ins} insertados, {upd} actualizados, {skipped} saltados, {err} errores{RESET}")
        self.stdout.write(f"{GREEN}Sincronización completa finalizada ✅{RESET}")
