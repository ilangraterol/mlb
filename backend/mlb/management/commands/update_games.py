# mlb/management/commands/update_games.py
from django.core.management.base import BaseCommand
from django.utils import timezone
from mlb.models import Game, Team, Season, Venue, Sport
from mlb.utils.api_helpers import fetch_api, h, GREEN, RED, RESET, YELLOW
from datetime import datetime, timedelta

class Command(BaseCommand):
    help = "Sincroniza Games usando /api/v1/schedule por rango de fechas para todos los sport IDs"

    def add_arguments(self, parser):
        # Establecer valores por defecto para las fechas (últimos 7 días)
        default_end = datetime.now().strftime("%Y-%m-%d")
        default_start = (datetime.now() - timedelta(days=7)).strftime("%Y-%m-%d")
        
        parser.add_argument("--start", default=default_start, help="YYYY-MM-DD (default: 7 days ago)")
        parser.add_argument("--end", default=default_end, help="YYYY-MM-DD (default: today)")

    def handle(self, *args, **opts):
        start, end = opts["start"], opts["end"]
        
        # Obtener todos los sportId
        try:
            sports_data = fetch_api("/api/v1/sports")
            sport_ids = [sport['id'] for sport in sports_data.get('sports', [])]
            self.stdout.write(f"{GREEN}Deportes encontrados: {sport_ids}{RESET}")
        except Exception as e:
            self.stdout.write(f"{RED}Error obteniendo deportes: {e}{RESET}")
            return

        total_ins, total_upd = 0, 0
        
        for sport_id in sport_ids:
            self.stdout.write(f"{GREEN}Procesando sportId={sport_id} ({start}..{end})...{RESET}")
            
            try:
                data = fetch_api(f"/api/v1/schedule?sportId={sport_id}&startDate={start}&endDate={end}&expand=schedule.teams,schedule.linescore,schedule.venue")
            except Exception as e:
                self.stdout.write(f"{YELLOW}Error obteniendo juegos para sportId={sport_id}: {e}{RESET}")
                continue

            ins, upd = 0, 0
            for dateblk in data.get("dates", []):
                for rec in dateblk.get("games", []):
                    gid = rec.get("gamePk")
                    if not gid:
                        continue
                    dh = h(rec)

                    # Obtener equipos
                    home_team_id = (rec.get("teams", {}).get("home", {}).get("team", {}) or {}).get("id")
                    away_team_id = (rec.get("teams", {}).get("away", {}).get("team", {}) or {}).get("id")
                    home = Team.objects.filter(id=home_team_id).first()
                    away = Team.objects.filter(id=away_team_id).first()

                    # Obtener temporada
                    season_year = rec.get("season")
                    season = Season.objects.filter(season_id=str(season_year), sport_id=sport_id).first() if season_year else None

                    # Obtener venue
                    venue_id = (rec.get("venue") or {}).get("id")
                    venue = Venue.objects.filter(id=venue_id).first()

                    fields = dict(
                        type=rec.get("gameType"),
                        double_header=rec.get("doubleHeader", "N"),
                        date=rec.get("gameDate"),
                        official_date=rec.get("officialDate"),
                        status=(rec.get("status") or {}).get("detailedState"),
                        home_team=home,
                        away_team=away,
                        season=season,
                        venue=venue,
                        content=rec,
                        description=rec.get("description", ""),
                        scheduled_innings=rec.get("scheduledInnings", 9),
                        inning_break_length=rec.get("inningBreakLength"),
                        game_number=rec.get("gameNumber", 1),
                        tiebreaker=rec.get("tiebreaker", "N"),
                        calendar_event_id=rec.get("calendarEventID"),
                        day_night=rec.get("dayNight", "day"),
                        series_description=rec.get("seriesDescription", ""),
                        games_in_series=rec.get("gamesInSeries"),
                        series_game_number=rec.get("seriesGameNumber"),
                        public_facing=rec.get("publicFacing", True),
                        gameday_type=rec.get("gamedayType"),
                        data_hash=dh,
                        last_updated=timezone.now(),
                        data=rec
                    )

                    obj, created = Game.objects.update_or_create(
                        id=gid,
                        defaults=fields
                    )

                    if created:
                        ins += 1
                    else:
                        upd += 1

            total_ins += ins
            total_upd += upd
            self.stdout.write(f"{GREEN}SportId={sport_id}: {ins} insertados, {upd} actualizados{RESET}")

        self.stdout.write(f"{GREEN}Total Games: {total_ins} insertados, {total_upd} actualizados{RESET}")