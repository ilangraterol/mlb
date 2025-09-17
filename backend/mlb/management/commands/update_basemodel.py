# mlb/management/commands/update_basemodel.py
import hashlib
from django.core.management.base import BaseCommand
from django.apps import apps
from django.db import transaction

GREEN = '\033[92m'; YELLOW = '\033[93m'; RED = '\033[91m'; RESET = '\033[0m'

class Command(BaseCommand):
    help = "Diagnóstico de BaseModel: verifica longitud de data_hash y normaliza (opcional)."

    def add_arguments(self, parser):
        parser.add_argument("--normalize", action="store_true",
                            help="Recalcula y fija data_hash=sha256(str(data))[:32] para registros con hash inválido.")

    def handle(self, *args, **options):
        self.stdout.write(f"{GREEN}Chequeando modelos BaseModel...{RESET}")
        basemodel_subclasses = []
        for model in apps.get_models():
            for f in model._meta.fields:
                if f.name == "data_hash":
                    basemodel_subclasses.append(model)
                    break

        self.stdout.write(f"Modelos detectados con data_hash: {', '.join(m.__name__ for m in basemodel_subclasses)}")

        if options["normalize"]:
            self.stdout.write(f"{YELLOW}Normalizando hashes a 32 chars (sha256 hex truncado)...{RESET}")
            with transaction.atomic():
                for M in basemodel_subclasses:
                    qs = M.objects.all().only("pk", "data_hash", "data")
                    fixed = 0
                    for obj in qs.iterator():
                        h = obj.data_hash or ""
                        if not isinstance(h, str) or len(h) not in (32, 64):
                            payload = obj.data or {}
                            h2 = hashlib.sha256(str(payload).encode("utf-8")).hexdigest()[:32]
                            M.objects.filter(pk=obj.pk).update(data_hash=h2)
                            fixed += 1
                    if fixed:
                        self.stdout.write(f"  - {M.__name__}: {fixed} normalizados")
        else:
            self.stdout.write(f"{YELLOW}Sugerencia:{RESET} cambia BaseModel.data_hash a max_length=64 y migra.")
