# mlb/management/commands/update_teams.py
from django.core.management.base import BaseCommand
from django.utils import timezone
from mlb.models import Team, Sport, League, Division, Conference, Venue
from mlb.utils.api_helpers import fetch_api, h, GREEN, RED, RESET, YELLOW

class Command(BaseCommand):
    help = "Sincroniza Teams desde /api/v1/teams para todos los sportId"

    def handle(self, *args, **opts):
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
            self.stdout.write(f"{GREEN}Procesando sportId={sport_id}...{RESET}")
            try:
                data = fetch_api(f"/api/v1/teams?sportId={sport_id}")
            except Exception as e:
                self.stdout.write(f"{RED}Error obteniendo equipos para sportId={sport_id}: {e}{RESET}")
                continue

            ins, upd = 0, 0
            for rec in data.get("teams", []):
                tid = rec.get("id")
                if not tid:
                    continue
                
                try:
                    dh = h(rec)

                    # Obtener objetos relacionados
                    league = None
                    if rec.get("league"):
                        league_id = rec["league"].get("id")
                        if league_id:
                            league, _ = League.objects.get_or_create(
                                id=league_id,
                                defaults={"name": rec["league"].get("name", "Por definir"), "sport_id": sport_id}
                            )

                    division = None
                    if rec.get("division"):
                        division_id = rec["division"].get("id")
                        if division_id:
                            division, _ = Division.objects.get_or_create(
                                id=division_id,
                                defaults={"name": rec["division"].get("name", "Por definir"), "league": league}
                            )

                    sport = None
                    if rec.get("sport"):
                        sport_id_api = rec["sport"].get("id")
                        if sport_id_api:
                            sport, _ = Sport.objects.get_or_create(
                                id=sport_id_api,
                                defaults={"name": rec["sport"].get("name", "Por definir"), "code": "TBD"}
                            )

                    # La API de teams no trae conference, quedará NULL a menos que lo asignes desde Division
                    conference = None
                    if division and division.conference:
                        conference = division.conference

                    venue = None
                    if rec.get("venue"):
                        venue_id = rec["venue"].get("id")
                        if venue_id:
                            venue, _ = Venue.objects.get_or_create(
                                id=venue_id,
                                defaults={"name": rec["venue"].get("name", "Por definir")}
                            )

                    spring_league = None
                    if rec.get("springLeague"):
                        spring_league_id = rec["springLeague"].get("id")
                        if spring_league_id:
                            spring_league, _ = League.objects.get_or_create(
                                id=spring_league_id,
                                defaults={"name": rec["springLeague"].get("name", "Por definir"), "sport": sport}
                            )

                    spring_venue = None
                    if rec.get("springVenue"):
                        spring_venue_id = rec["springVenue"].get("id")
                        if spring_venue_id:
                            spring_venue, _ = Venue.objects.get_or_create(
                                id=spring_venue_id,
                                defaults={"name": "Por definir"}  # La API no siempre da el nombre en springVenue
                            )

                    # Proporcionar valores por defecto para campos opcionales
                    defaults = dict(
                        name=rec.get("name"),
                        link=rec.get("link"),
                        active=rec.get("active", True),
                        season=rec.get("season"),
                        team_code=rec.get("teamCode"),
                        file_code=rec.get("fileCode"),
                        abbreviation=rec.get("abbreviation"),
                        team_name=rec.get("teamName"),
                        location_name=rec.get("locationName"),
                        first_year_of_play=rec.get("firstYearOfPlay"),
                        short_name=rec.get("shortName"),
                        franchise_name=rec.get("franchiseName", ""),  # Valor por defecto
                        club_name=rec.get("clubName", ""),  # Valor por defecto
                        all_star_status=rec.get("allStarStatus"),
                        parent_org_id=rec.get("parentOrgId"),
                        parent_org_name=rec.get("parentOrgName"),
                        venue=venue,
                        league=league,
                        division=division,
                        sport=sport,
                        conference=conference,
                        spring_league=spring_league,
                        spring_venue=spring_venue,
                        data_hash=dh,
                        last_updated=timezone.now(),
                        data=rec
                    )

                    obj, created = Team.objects.update_or_create(
                        id=tid,
                        defaults=defaults
                    )

                    if created:
                        ins += 1
                    else:
                        upd += 1
                        
                except Exception as e:
                    self.stdout.write(f"{YELLOW}Error procesando equipo {tid}: {e}{RESET}")
                    continue

            total_ins += ins
            total_upd += upd
            self.stdout.write(f"{GREEN}SportId={sport_id}: {ins} insertados, {upd} actualizados{RESET}")

        self.stdout.write(f"{GREEN}Total Teams: {total_ins} insertados, {total_upd} actualizados{RESET}")