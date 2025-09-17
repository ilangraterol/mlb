from django.core.management.base import BaseCommand, CommandError
from django.core.management import call_command
import datetime

GREEN = '\033[92m'
YELLOW = '\033[93m'
RED = '\033[91m'
RESET = '\033[0m'


class Command(BaseCommand):
    help = "Ejecuta en orden todos los comandos de actualización de la API de MLB"

    COMMANDS = [
        "update_basemodel",
        "update_sports",
        "update_leagues",
        "update_conferences",
        "update_divisions",
        "update_positions",
        "update_venues",
        "update_teams",
        "update_seasons",
        "update_games",
        "update_persons",
        "update_stats",   
        "update_jobs",
        "update_awards",
        "update_awards_recipients",
        "update_transactions",
        # "update_attendances",
        # "update_home_run_dervy",
        # "update_drafts",
        # "update_drafts_picks",
        # "update_standing",
    ]

    def handle(self, *args, **options):
        self.stdout.write(f"{GREEN}Iniciando sincronización completa de datos MLB...{RESET}")
        current_year = datetime.date.today().year

        for cmd in self.COMMANDS:
            try:
                self.stdout.write(f"{YELLOW}>>> Ejecutando {cmd}...{RESET}")
                if cmd == "update_stats":
                    # 👇 forzamos que solo traiga temporada actual
                    call_command(cmd, season=current_year)
                else:
                    call_command(cmd)
                self.stdout.write(f"{GREEN}✔ {cmd} completado con éxito{RESET}")
            except CommandError as e:
                self.stdout.write(f"{RED}✘ Error en {cmd}: {e}{RESET}")
            except Exception as e:
                self.stdout.write(f"{RED}✘ Excepción inesperada en {cmd}: {e}{RESET}")

        self.stdout.write(f"{GREEN}Sincronización completa finalizada ✅{RESET}")
