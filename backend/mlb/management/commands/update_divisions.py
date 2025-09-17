# mlb/management/commands/update_divisions.py
from django.core.management.base import BaseCommand
from django.utils import timezone
from mlb.models import Division, League, Conference, Sport
from mlb.utils.api_helpers import fetch_api, h, GREEN, RED, RESET

class Command(BaseCommand):
    help = "Sincroniza Divisions desde /api/v1/divisions (todas) o filtradas por leagueId"

    def add_arguments(self, parser):
        parser.add_argument("--league-id", type=int, help="Opcional: limitar a una liga")

    def handle(self, *args, **opts):
        endpoint = "/api/v1/divisions"
        if opts.get("league_id"):
            endpoint += f"?leagueId={opts['league_id']}"

        self.stdout.write(f"{GREEN}Iniciando actualización de Divisiones...{RESET}")
        try:
            data = fetch_api(endpoint)
        except Exception as e:
            self.stdout.write(f"{RED}Error: {e}{RESET}")
            return

        inserted, updated = 0, 0
        for rec in data.get("divisions", []):
            did = rec.get("id")
            if not did:
                continue
            dh = h(rec)

            # Obtener objetos relacionados
            league = None
            if rec.get("league"):
                league, _ = League.objects.get_or_create(
                    id=rec["league"]["id"],
                    defaults={"name": "Por definir", "code": "TBD"}
                )

            conference = None
            if rec.get("conference"):
                conference, _ = Conference.objects.get_or_create(
                    id=rec["conference"]["id"],
                    defaults={"name": "Por definir", "league": league}
                )

            sport = None
            if rec.get("sport"):
                sport, _ = Sport.objects.get_or_create(
                    id=rec["sport"]["id"],
                    defaults={"name": "Por definir", "code": "TBD"}
                )

            # Crear o actualizar la división
            defaults = {
                "name": rec.get("name"),
                "name_short": rec.get("nameShort"),
                "abbreviation": rec.get("abbreviation"),
                "season": rec.get("season"),
                "has_wildcard": rec.get("hasWildcard", False),
                "sort_order": rec.get("sortOrder"),
                "num_playoff_teams": rec.get("numPlayoffTeams"),
                "active": rec.get("active", True),
                "league": league,
                "conference": conference,
                "sport": sport,
                "data_hash": dh,
                "last_updated": timezone.now(),
                "data": rec
            }

            obj, created = Division.objects.update_or_create(
                id=did,
                defaults=defaults
            )

            if created:
                inserted += 1
            else:
                updated += 1

        self.stdout.write(f"{GREEN}Divisiones actualizadas: {inserted} insertadas, {updated} actualizadas{RESET}")