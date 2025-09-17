from django.core.management.base import BaseCommand
from django.utils import timezone
from mlb.models import Job, Person, Team
from mlb.utils.api_helpers import fetch_api, h, GREEN, RED, YELLOW, RESET
import urllib.request, json

API = "https://statsapi.mlb.com"

def fetch_person(pid):
    """Devuelve info básica de una persona desde la API"""
    try:
        with urllib.request.urlopen(f"{API}/api/v1/people/{pid}") as r:
            data = json.loads(r.read().decode("utf-8"))
            return data.get("people", [])[0] if data.get("people") else None
    except Exception:
        return None

class Command(BaseCommand):
    help = "Sincroniza Jobs (coaches/staff) desde rosterType=coach"

    def handle(self, *args, **opts):
        team_ids = list(Team.objects.values_list("id", flat=True))
        total = len(team_ids)

        ins, upd, skipped, err = 0, 0, 0, 0

        self.stdout.write(f"{GREEN}Iniciando actualización de Jobs (coaches/staff)...{RESET}")

        for idx, tid in enumerate(team_ids, start=1):
            pct = (idx / total) * 100
            self.stdout.write(f"[{idx}/{total}] Procesando team {tid} - {pct:.1f}%")

            try:
                data = fetch_api(f"/api/v1/teams/{tid}/roster?rosterType=coach")
            except Exception as e:
                self.stdout.write(f"{YELLOW}Error en team {tid}: {e}{RESET}")
                err += 1
                continue

            for rec in data.get("roster", []):
                person_id = (rec.get("person") or {}).get("id")
                if not person_id:
                    skipped += 1
                    continue

                # Buscar o crear Person
                person = Person.objects.filter(id=person_id).first()
                if not person:
                    pdata = fetch_person(person_id)
                    if pdata:
                        person = Person.objects.create(
                            id=person_id,
                            full_name=pdata.get("fullName"),
                            first_name=pdata.get("firstName"),
                            last_name=pdata.get("lastName"),
                            link=pdata.get("link", ""),
                            gender=pdata.get("gender", "U"),
                            is_player=False,
                            data=pdata
                        )
                    else:
                        self.stdout.write(f"{YELLOW}No se pudo obtener info de Person {person_id}{RESET}")
                        skipped += 1
                        continue

                team = Team.objects.filter(id=tid).first()
                if not team:
                    skipped += 1
                    continue

                fields = dict(
                    person=person,
                    team=team,
                    title=rec.get("position", {}).get("name", "Coach"),
                    job_type="coach",
                    is_current=True,
                    last_updated=timezone.now(),
                    data_hash=h(rec),
                    data=rec,
                )

                obj, created = Job.objects.update_or_create(
                    id=person_id * 1000 + tid,  # genera un ID único a partir de persona+equipo
                    defaults=fields
                )
                if created:
                    ins += 1
                else:
                    upd += 1

        self.stdout.write(
            f"{GREEN}Jobs OK: {ins} insertados, {upd} actualizados, {skipped} saltados, {err} errores{RESET}"
        )
        self.stdout.write(f"{GREEN}Sincronización completa finalizada ✅{RESET}")
