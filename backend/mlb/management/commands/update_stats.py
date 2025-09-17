from django.core.management.base import BaseCommand
from django.utils import timezone
from mlb.models import Person, Team, Season, Stats
from mlb.utils.api_helpers import fetch_api, h, GREEN, RED, YELLOW, RESET
import time, datetime

class Command(BaseCommand):
    help = "Sincroniza estadísticas de jugadores desde /api/v1/people/{id}/stats"

    def add_arguments(self, parser):
        parser.add_argument("--season", type=int, default=None, help="Año de la temporada (default: año actual)")
        parser.add_argument("--team-id", type=int, help="Opcional: limitar a un equipo específico")
        parser.add_argument("--limit", type=int, help="Opcional: limitar número de jugadores procesados")
        parser.add_argument("--sleep", type=float, default=0.0, help="Tiempo (segundos) para pausar entre jugadores")

    def handle(self, *args, **opts):
        # Año actual por defecto
        season = opts.get("season") or datetime.date.today().year
        team_id = opts.get("team_id")
        limit = opts.get("limit")
        sleep_time = opts.get("sleep", 0.0)

        qs = Person.objects.filter(is_player=True)
        if team_id:
            qs = qs.filter(trabajos__team_id=team_id).distinct()
        if limit:
            qs = qs[:limit]

        total = qs.count()
        self.stdout.write(f"{GREEN}Procesando {total} jugadores para la temporada {season}...{RESET}")

        ins, upd, skipped, err = 0, 0, 0, 0

        for idx, person in enumerate(qs, start=1):
            try:
                # Mostrar progreso
                pct = (idx / total) * 100 if total else 0
                self.stdout.write(f"[{idx}/{total}] {person.full_name} (ID={person.id}) - {pct:.1f}%")

                # Endpoint
                url = f"/api/v1/people/{person.id}/stats?stats=season&season={season}"
                data = fetch_api(url)

                for statblk in data.get("stats", []):
                    stats_type = statblk.get("type", {}).get("displayName") or statblk.get("type", {}).get("name")
                    group = statblk.get("group", {}).get("displayName") or statblk.get("group", {}).get("name")

                    for split in statblk.get("splits", []):
                        sseason = str(split.get("season")) if split.get("season") else str(season)
                        team_id_api = (split.get("team") or {}).get("id")
                        team = Team.objects.filter(id=team_id_api).first() if team_id_api else None

                        season_obj = Season.objects.filter(season_id=sseason, sport_id=1).first() if sseason else None

                        # Calcular hash para comparar
                        dh = h(split)

                        # Buscar si ya existe
                        existing = Stats.objects.filter(
                            person=person,
                            team=team,
                            season=season_obj,
                            game_type=split.get("gameType", "R"),
                            stats_type=stats_type,
                        ).first()

                        if existing and existing.data_hash == dh:
                            skipped += 1
                            continue  # No hay cambios → saltar

                        fields = dict(
                            person=person,
                            team=team,
                            season=season_obj,
                            game_type=split.get("gameType", "R"),
                            stats_type=stats_type,
                            stats_group=group,
                            stats=split.get("stat", {}),
                            splits=split,
                            data_hash=dh,
                            last_updated=timezone.now(),
                            data=split,
                        )

                        if existing:
                            for k, v in fields.items():
                                setattr(existing, k, v)
                            existing.save()
                            upd += 1
                        else:
                            Stats.objects.create(**fields)
                            ins += 1

            except Exception as e:
                self.stdout.write(f"{YELLOW}Error con jugador {person.id} ({person.full_name}): {e}{RESET}")
                err += 1
                continue

            if sleep_time > 0:
                time.sleep(sleep_time)

        self.stdout.write(
            f"{GREEN}Stats OK: {ins} insertados, {upd} actualizados, {skipped} sin cambios, {err} errores{RESET}"
        )
