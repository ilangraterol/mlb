# mlb/management/commands/update_seasons.py
from django.core.management.base import BaseCommand
from django.utils import timezone
from mlb.models import Season, Sport
from mlb.utils.api_helpers import fetch_api, h, GREEN, RED, RESET, YELLOW
import datetime

class Command(BaseCommand):
    help = "Sincroniza Seasons para todos los sportId y los últimos 5 años"

    def handle(self, *args, **opts):
        # Obtener todos los sportId
        try:
            sports_data = fetch_api("/api/v1/sports")
            sport_ids = [sport['id'] for sport in sports_data.get('sports', [])]
            self.stdout.write(f"{GREEN}Deportes encontrados: {sport_ids}{RESET}")
        except Exception as e:
            self.stdout.write(f"{RED}Error obteniendo deportes: {e}{RESET}")
            return

        # Obtener los últimos 5 años (incluyendo el actual)
        current_year = datetime.date.today().year
        years = list(range(current_year - 4, current_year + 1))
        self.stdout.write(f"{GREEN}Años a procesar: {years}{RESET}")

        total_ins, total_upd = 0, 0
        for sport_id in sport_ids:
            self.stdout.write(f"{GREEN}Procesando sportId={sport_id}...{RESET}")
            
            # Obtener o crear el objeto Sport
            sport, created = Sport.objects.get_or_create(
                id=sport_id,
                defaults={"name": f"Deporte {sport_id}", "code": f"SP{sport_id}"}
            )

            sport_ins, sport_upd = 0, 0
            for year in years:
                self.stdout.write(f"  Procesando año {year}...")
                try:
                    data = fetch_api(f"/api/v1/seasons?sportId={sport_id}&season={year}")
                except Exception as e:
                    self.stdout.write(f"{YELLOW}Error obteniendo temporadas para sportId={sport_id}, año={year}: {e}{RESET}")
                    continue

                for rec in data.get("seasons", []):
                    sid = rec.get("seasonId") or rec.get("season")
                    if not sid:
                        continue
                    
                    try:
                        dh = h(rec)

                        # Mapeo de campos
                        fields = {
                            "sport": sport,
                            "has_wildcard": rec.get("hasWildcard", False),
                            "preseason_start_date": rec.get("preSeasonStartDate") or rec.get("preseasonStartDate"),
                            "preseason_end_date": rec.get("preSeasonEndDate") or rec.get("preseasonEndDate"),
                            "season_start_date": rec.get("seasonStartDate"),
                            "spring_start_date": rec.get("springStartDate"),
                            "spring_end_date": rec.get("springEndDate"),
                            "regular_season_start_date": rec.get("regularSeasonStartDate"),
                            "last_date_1st_half": rec.get("lastDate1stHalf"),
                            "all_star_date": rec.get("allStarDate"),
                            "first_date_2nd_half": rec.get("firstDate2ndHalf"),
                            "regular_season_end_date": rec.get("regularSeasonEndDate"),
                            "postseason_start_date": rec.get("postSeasonStartDate") or rec.get("postseasonStartDate"),
                            "postseason_end_date": rec.get("postSeasonEndDate") or rec.get("postseasonEndDate"),
                            "season_end_date": rec.get("seasonEndDate"),
                            "offseason_start_date": rec.get("offseasonStartDate"),
                            "offseason_end_date": rec.get("offSeasonEndDate") or rec.get("offseasonEndDate"),
                            "season_level_gameday_type": rec.get("seasonLevelGamedayType"),
                            "game_level_gameday_type": rec.get("gameLevelGamedayType"),
                            "qualifier_plate_appearances": rec.get("qualifierPlateAppearances"),
                            "qualifier_outs_pitched": rec.get("qualifierOutsPitched"),
                            "data_hash": dh,
                            "last_updated": timezone.now(),
                            "data": rec
                        }

                        # Buscar o crear la temporada
                        obj, created = Season.objects.update_or_create(
                            season_id=sid,
                            sport=sport,
                            defaults=fields
                        )

                        if created:
                            sport_ins += 1
                        else:
                            sport_upd += 1
                            
                    except Exception as e:
                        self.stdout.write(f"{YELLOW}Error procesando temporada {sid} para sportId={sport_id}, año={year}: {e}{RESET}")
                        continue

            total_ins += sport_ins
            total_upd += sport_upd
            self.stdout.write(f"{GREEN}SportId={sport_id}: {sport_ins} insertados, {sport_upd} actualizados{RESET}")

        self.stdout.write(f"{GREEN}Total Seasons: {total_ins} insertados, {total_upd} actualizados{RESET}")