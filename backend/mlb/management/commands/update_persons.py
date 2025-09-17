# mlb/management/commands/update_persons.py
import urllib.request, json, hashlib
from django.utils import timezone
from django.core.management.base import BaseCommand
from mlb.models import Team, Person, Position
from mlb.utils.api_helpers import GREEN, YELLOW, RED, BLUE, RESET

API = "https://statsapi.mlb.com"

def fetch_api(endpoint):
    with urllib.request.urlopen(API + endpoint) as r:
        return json.loads(r.read().decode("utf-8"))

def h(data):
    return hashlib.sha256(json.dumps(data, sort_keys=True).encode("utf-8")).hexdigest()[:32]

class Command(BaseCommand):
    help = "Actualiza Person desde rosters por equipo"

    def add_arguments(self, parser):
        parser.add_argument("--season", type=int, default=2025)
        parser.add_argument("--include-coaches", action="store_true", help="Intenta roster de coaches además del active")
        parser.add_argument("--team-id", type=int, help="Opcional: procesar solo un equipo específico")

    def handle(self, *args, **opts):
        season = opts["season"]
        include_coaches = opts["include_coaches"]
        team_id = opts.get("team_id")
        
        self.stdout.write(f"{GREEN}Iniciando Personas (season={season})...{RESET}")

        # Obtener equipos a procesar
        if team_id:
            team_ids = [team_id]
            self.stdout.write(f"{GREEN}Procesando solo equipo ID: {team_id}{RESET}")
        else:
            team_ids = list(Team.objects.values_list("id", flat=True))
            self.stdout.write(f"{GREEN}Procesando {len(team_ids)} equipos{RESET}")

        ins, upd = 0, 0
        for tid in team_ids:
            for roster_type in (["active"] + (["coach"] if include_coaches else [])):
                endpoint = f"/api/v1/teams/{tid}/roster?season={season}&rosterType={roster_type}"
                try:
                    roster = fetch_api(endpoint)
                except Exception as e:
                    self.stdout.write(f"{YELLOW}Error roster team {tid}: {e}{RESET}")
                    continue

                # Agrupar IDs de personas para obtenerlos en lotes
                person_ids = []
                for p in roster.get("roster", []):
                    pid = (p.get("person") or {}).get("id")
                    if pid:
                        person_ids.append(str(pid))

                if not person_ids:
                    continue

                # Obtener datos de personas en lotes (máximo 50 por solicitud)
                for i in range(0, len(person_ids), 50):
                    batch_ids = person_ids[i:i+50]
                    try:
                        pdata = fetch_api(f"/api/v1/people?personIds={','.join(batch_ids)}")
                    except Exception as e:
                        self.stdout.write(f"{YELLOW}Error obteniendo personas: {e}{RESET}")
                        continue

                    for rec in pdata.get("people", []):
                        obj_id = rec.get("id")
                        if not obj_id:
                            continue
                        dh = h(rec)

                        pos_code = (rec.get("primaryPosition") or {}).get("code")
                        position = Position.objects.filter(code=pos_code).first() if pos_code else None

                        fields = dict(
                            full_name=rec.get("fullName"),
                            link=rec.get("link") or "",
                            first_name=rec.get("firstName"),
                            last_name=rec.get("lastName"),
                            active=rec.get("active", True),
                            primary_number=rec.get("primaryNumber"),
                            birth_date=rec.get("birthDate") or None,
                            current_age=rec.get("currentAge"),
                            birth_city=rec.get("birthCity"),
                            birth_state=rec.get("birthStateProvince"),
                            birth_country=rec.get("birthCountry"),
                            height=rec.get("height"),
                            weight=rec.get("weight"),
                            use_name=rec.get("useName"),
                            use_last_name=rec.get("useLastName"),
                            middle_name=rec.get("middleName"),
                            boxscore_name=rec.get("boxscoreName"),
                            nick_name=rec.get("nickName"),
                            gender=rec.get("gender") or "U",
                            is_player=rec.get("isPlayer", True),
                            is_verified=rec.get("isVerified", False),
                            draft_year=rec.get("draftYear"),
                            pronunciation=rec.get("pronunciation"),
                            name_first_last=rec.get("nameFirstLast") or f"{rec.get('firstName','')} {rec.get('lastName','')}".strip(),
                            name_slug=rec.get("nameSlug"),
                            first_last_name=rec.get("firstLastName"),
                            last_first_name=rec.get("lastFirstName"),
                            last_init_name=rec.get("lastInitName"),
                            init_last_name=rec.get("initLastName"),
                            full_fml_name=rec.get("fullFMLName"),
                            full_lfm_name=rec.get("fullLFMName"),
                            mlb_debut_date=rec.get("mlbDebutDate") or None,
                            bat_side=(rec.get("batSide") or {}).get("code"),
                            pitch_hand=(rec.get("pitchHand") or {}).get("code"),
                            strike_zone_top=rec.get("strikeZoneTop"),
                            strike_zone_bottom=rec.get("strikeZoneBottom"),
                            primary_position=position,
                            data_hash=dh,
                            last_updated=timezone.now(),
                            data=rec
                        )

                        obj, created = Person.objects.update_or_create(
                            id=obj_id,
                            defaults=fields
                        )

                        if created:
                            ins += 1
                        else:
                            upd += 1

        self.stdout.write(f"{GREEN}Persons OK: {ins} insertados, {upd} actualizados{RESET}")