from django.db import models
from django.utils.translation import gettext_lazy as _


class BaseModel(models.Model):
    """Modelo base con campos comunes para todos los modelos."""
    data_hash = models.CharField(_("hash de datos"), max_length=32, blank=True, null=True)
    last_updated = models.DateTimeField(_("última actualización"), auto_now=True)
    data = models.JSONField(_("datos crudos"), default=dict, blank=True)

    class Meta:
        abstract = True


class Sport(BaseModel):
    """Modelo para deportes (MLB, MiLB, etc.)"""
    id = models.IntegerField(primary_key=True, verbose_name=_("ID"))
    name = models.CharField(_("nombre"), max_length=100)
    code = models.CharField(_("código"), max_length=10)

    class Meta:
        verbose_name = _("Deporte")
        verbose_name_plural = _("Deportes")
        db_table = "deporte"

    def __str__(self):
        return self.name


class League(BaseModel):
    """Modelo para ligas"""
    id = models.IntegerField(primary_key=True, verbose_name=_("ID"))
    name = models.CharField(_("nombre"), max_length=100)
    sport = models.ForeignKey(Sport, on_delete=models.CASCADE, related_name='ligas', verbose_name=_("deporte"))

    class Meta:
        verbose_name = _("Liga")
        verbose_name_plural = _("Ligas")
        db_table = "liga"

    def __str__(self):
        return self.name


class Conference(BaseModel):
    """Modelo para conferencias"""
    id = models.IntegerField(primary_key=True, verbose_name=_("ID"))
    name = models.CharField(_("nombre"), max_length=100)
    abbreviation = models.CharField(_("abreviatura"), max_length=20, blank=True, null=True)
    has_wildcard = models.BooleanField(_("tiene wildcard"), default=False)
    name_short = models.CharField(_("nombre corto"), max_length=100, blank=True, null=True)
    league = models.ForeignKey(
        League, on_delete=models.CASCADE, related_name='conferencias', verbose_name=_("liga")
    )
    sport = models.ForeignKey(
        Sport, on_delete=models.CASCADE, related_name='conferencias', verbose_name=_("deporte"), null=True, blank=True
    )

    class Meta:
        verbose_name = _("Conferencia")
        verbose_name_plural = _("Conferencias")
        db_table = "conferencia"

    def __str__(self):
        return self.name

        return self.name


class Division(BaseModel):
    """Modelo para divisiones"""
    id = models.IntegerField(primary_key=True, verbose_name=_("ID"))
    name = models.CharField(_("nombre"), max_length=100)
    name_short = models.CharField(_("nombre corto"), max_length=100, blank=True, null=True)
    abbreviation = models.CharField(_("abreviatura"), max_length=20, blank=True, null=True)
    season = models.CharField(_("temporada"), max_length=10, blank=True, null=True)
    has_wildcard = models.BooleanField(_("tiene wildcard"), default=False)
    sort_order = models.IntegerField(_("orden de clasificación"), null=True, blank=True)
    num_playoff_teams = models.IntegerField(_("número de equipos en playoff"), null=True, blank=True)
    active = models.BooleanField(_("activo"), default=True)

    # Relaciones
    league = models.ForeignKey(
        League, on_delete=models.CASCADE, related_name='divisiones', verbose_name=_("liga")
    )
    sport = models.ForeignKey(
        Sport, on_delete=models.CASCADE, related_name='divisiones', verbose_name=_("deporte"),
        null=True, blank=True
    )
    conference = models.ForeignKey(
        Conference, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='divisiones', verbose_name=_("conferencia")
    )

    class Meta:
        verbose_name = _("División")
        verbose_name_plural = _("Divisiones")
        db_table = "division"

    def __str__(self):
        return self.name


class Position(BaseModel):
    code = models.CharField(primary_key=True, max_length=10, verbose_name=_("código"))
    name = models.CharField(_("nombre"), max_length=100)
    type = models.CharField(_("tipo"), max_length=50)
    abbreviation = models.CharField(_("abreviatura"), max_length=10)
    formal_name = models.CharField(_("nombre formal"), max_length=100, blank=True, null=True)
    display_name = models.CharField(_("nombre para mostrar"), max_length=100, blank=True, null=True)
    short_name = models.CharField(_("nombre corto"), max_length=50, blank=True, null=True)
    is_pitcher = models.BooleanField(_("es lanzador"), default=False)
    is_fielder = models.BooleanField(_("es fildeador"), default=False)
    is_outfield = models.BooleanField(_("es jardín"), default=False)
    is_game_position = models.BooleanField(_("es posición de juego"), default=False)

    class Meta:
        verbose_name = _("Posición")
        verbose_name_plural = _("Posiciones")
        db_table = "posicion"

    def __str__(self):
        return self.name

class Venue(BaseModel):
    """Modelo para estadios"""
    id = models.IntegerField(primary_key=True, verbose_name=_("ID"))
    name = models.CharField(_("nombre"), max_length=100)
    link = models.CharField(_("enlace"), max_length=255, blank=True, null=True)
    active = models.BooleanField(_("activo"), default=True)
    season = models.CharField(_("temporada"), max_length=10, blank=True, null=True)

    class Meta:
        verbose_name = _("Estadio")
        verbose_name_plural = _("Estadios")
        db_table = "estadio"

    def __str__(self):
        return self.name

class Team(BaseModel):
    """Modelo para equipos"""
    id = models.IntegerField(primary_key=True, verbose_name=_("ID"))
    name = models.CharField(_("nombre"), max_length=100)
    link = models.CharField(_("enlace"), max_length=255, blank=True, null=True)
    active = models.BooleanField(_("activo"), default=True)
    season = models.IntegerField(_("temporada"), blank=True, null=True)  # Hacer opcional
    team_code = models.CharField(_("código de equipo"), max_length=10, blank=True, null=True)
    file_code = models.CharField(_("código de archivo"), max_length=20, blank=True, null=True)
    abbreviation = models.CharField(_("abreviatura"), max_length=10, blank=True, null=True)  # Hacer opcional
    team_name = models.CharField(_("nombre de equipo"), max_length=100, blank=True, null=True)  # Hacer opcional
    location_name = models.CharField(_("ubicación"), max_length=100, null=True, blank=True)
    first_year_of_play = models.CharField(_("primer año de juego"), max_length=10, blank=True, null=True)
    short_name = models.CharField(_("nombre corto"), max_length=50, blank=True, null=True)  # Hacer opcional
    franchise_name = models.CharField(_("nombre de franquicia"), max_length=100, blank=True, null=True)  # Hacer opcional
    club_name = models.CharField(_("nombre de club"), max_length=100, blank=True, null=True)  # Hacer opcional
    all_star_status = models.CharField(_("estatus all star"), max_length=5, blank=True, null=True)
    parent_org_id = models.IntegerField(_("ID organización padre"), null=True, blank=True)
    parent_org_name = models.CharField(_("nombre organización padre"), max_length=100, blank=True, null=True)

    # Relaciones
    venue = models.ForeignKey(Venue, on_delete=models.SET_NULL, null=True, blank=True,
                            related_name='equipos', verbose_name=_("estadio"))
    league = models.ForeignKey(League, on_delete=models.SET_NULL, null=True, blank=True,
                            related_name='equipos', verbose_name=_("liga"))
    division = models.ForeignKey(Division, on_delete=models.SET_NULL, null=True, blank=True,
                                 related_name='equipos', verbose_name=_("división"))
    sport = models.ForeignKey(Sport, on_delete=models.SET_NULL, null=True, blank=True,
                              related_name='equipos', verbose_name=_("deporte"))
    conference = models.ForeignKey(Conference, on_delete=models.SET_NULL, null=True, blank=True,
                            related_name='equipos', verbose_name=_("conferencia"))
    spring_league = models.ForeignKey(League, on_delete=models.SET_NULL, null=True, blank=True,
                            related_name='equipos_primavera', verbose_name=_("liga de primavera"))
    spring_venue = models.ForeignKey(Venue, on_delete=models.SET_NULL, null=True, blank=True,
                            related_name='estadios_primavera', verbose_name=_("estadio de primavera"))

    class Meta:
        verbose_name = _("Equipo")
        verbose_name_plural = _("Equipos")
        db_table = "equipo"

    def __str__(self):
        return self.name

class Season(BaseModel):
    """Modelo para temporadas"""
    id = models.AutoField(primary_key=True, verbose_name=_("ID"))
    season_id = models.CharField(_("ID de temporada"), max_length=10)
    sport = models.ForeignKey(Sport, on_delete=models.CASCADE, related_name='temporadas', 
                            verbose_name=_("deporte"), null=True, blank=True)
    has_wildcard = models.BooleanField(_("tiene wildcard"), default=False)

    preseason_start_date = models.DateField(_("inicio pretemporada"), null=True, blank=True)
    preseason_end_date = models.DateField(_("fin pretemporada"), null=True, blank=True)
    season_start_date = models.DateField(_("inicio de temporada"), null=True, blank=True)
    spring_start_date = models.DateField(_("inicio primavera"), null=True, blank=True)
    spring_end_date = models.DateField(_("fin primavera"), null=True, blank=True)
    regular_season_start_date = models.DateField(_("inicio temporada regular"), null=True, blank=True)
    last_date_1st_half = models.DateField(_("último día primera mitad"), null=True, blank=True)
    all_star_date = models.DateField(_("juego de estrellas"), null=True, blank=True)
    first_date_2nd_half = models.DateField(_("primer día segunda mitad"), null=True, blank=True)
    regular_season_end_date = models.DateField(_("fin temporada regular"), null=True, blank=True)
    postseason_start_date = models.DateField(_("inicio postemporada"), null=True, blank=True)
    postseason_end_date = models.DateField(_("fin postemporada"), null=True, blank=True)
    season_end_date = models.DateField(_("fin de temporada"), null=True, blank=True)
    offseason_start_date = models.DateField(_("inicio offseason"), null=True, blank=True)
    offseason_end_date = models.DateField(_("fin offseason"), null=True, blank=True)

    season_level_gameday_type = models.CharField(_("tipo gameday nivel temporada"), max_length=5, blank=True, null=True)
    game_level_gameday_type = models.CharField(_("tipo gameday nivel juego"), max_length=5, blank=True, null=True)

    qualifier_plate_appearances = models.FloatField(_("PA clasificador"), null=True, blank=True)
    qualifier_outs_pitched = models.FloatField(_("outs lanzados clasificadores"), null=True, blank=True)

    class Meta:
        unique_together = ('season_id', 'sport')
        verbose_name = _("Temporada")
        verbose_name_plural = _("Temporadas")
        db_table = "temporada"

    def __str__(self):
        if self.sport:
            return f"{self.season_id} - {self.sport.name}"
        return f"{self.season_id}"

class Game(BaseModel):
    """Modelo para juegos"""
    id = models.IntegerField(primary_key=True, verbose_name=_("ID"))
    type = models.CharField(_("tipo"), max_length=50)
    double_header = models.CharField(_("doble jornada"), max_length=1)
    date = models.DateTimeField(_("fecha"))
    official_date = models.DateField(_("fecha oficial"))
    status = models.CharField(_("estado"), max_length=50)
    home_team = models.ForeignKey(Team, on_delete=models.SET_NULL, null=True, blank=True,
                                related_name='juegos_local', verbose_name=_("equipo local"))
    away_team = models.ForeignKey(Team, on_delete=models.SET_NULL, null=True, blank=True,
                                related_name='juegos_visitante', verbose_name=_("equipo visitante"))
    season = models.ForeignKey(Season, on_delete=models.SET_NULL, null=True, blank=True,
                            related_name='juegos', verbose_name=_("temporada"))
    venue = models.ForeignKey(Venue, on_delete=models.SET_NULL, null=True, blank=True,
                            related_name='juegos', verbose_name=_("estadio"))
    content = models.JSONField(_("contenido"), default=dict)
    description = models.TextField(_("descripción"), blank=True)
    scheduled_innings = models.IntegerField(_("entradas programadas"), default=9)
    inning_break_length = models.IntegerField(_("duración descanso entradas"), null=True, blank=True)
    game_number = models.IntegerField(_("número de juego"), default=1)
    tiebreaker = models.CharField(_("desempate"), max_length=1, default='N')
    calendar_event_id = models.CharField(_("ID de calendario"), max_length=100, blank=True, null=True)
    day_night = models.CharField(_("día/noche"), max_length=5)  # Cambiado de 1 a 5 para soportar "day" y "night"
    series_description = models.CharField(_("descripción serie"), max_length=100, blank=True)
    games_in_series = models.IntegerField(_("juegos en serie"), null=True, blank=True)
    series_game_number = models.IntegerField(_("número de juego en serie"), null=True, blank=True)
    public_facing = models.BooleanField(_("público"), default=True)
    gameday_type = models.CharField(_("tipo de gameday"), max_length=1, blank=True, null=True)

    class Meta:
        verbose_name = _("Juego")
        verbose_name_plural = _("Juegos")
        db_table = "juego"

    def __str__(self):
        return f"{self.away_team} @ {self.home_team} - {self.date}"

class Person(BaseModel):
    """Modelo para personas (jugadores, managers, etc.)"""
    id = models.IntegerField(primary_key=True, verbose_name=_("ID"))
    full_name = models.CharField(_("nombre completo"), max_length=100)
    link = models.CharField(_("enlace"), max_length=255)
    first_name = models.CharField(_("nombre"), max_length=50)
    last_name = models.CharField(_("apellido"), max_length=50)
    primary_number = models.CharField(_("número principal"), max_length=10, blank=True, null=True)
    birth_date = models.DateField(_("fecha de nacimiento"), null=True, blank=True)
    current_age = models.IntegerField(_("edad actual"), null=True, blank=True)
    birth_city = models.CharField(_("ciudad natal"), max_length=100, blank=True, null=True)
    birth_state = models.CharField(_("estado natal"), max_length=50, blank=True, null=True)
    birth_country = models.CharField(_("país natal"), max_length=50, blank=True, null=True)
    height = models.CharField(_("altura"), max_length=10, blank=True, null=True)
    weight = models.IntegerField(_("peso"), null=True, blank=True)
    active = models.BooleanField(_("activo"), default=True)
    primary_position = models.ForeignKey(Position, on_delete=models.SET_NULL, null=True, blank=True,
                                        related_name='jugadores', verbose_name=_("posición principal"))
    use_name = models.CharField(_("nombre de uso"), max_length=50, blank=True, null=True)
    use_last_name = models.CharField(_("apellido de uso"), max_length=50, blank=True, null=True)
    middle_name = models.CharField(_("segundo nombre"), max_length=50, blank=True, null=True)
    boxscore_name = models.CharField(_("nombre en boxscore"), max_length=50, blank=True, null=True)
    nick_name = models.CharField(_("apodo"), max_length=50, blank=True, null=True)
    gender = models.CharField(_("género"), max_length=1)
    is_player = models.BooleanField(_("es jugador"), default=True)
    is_verified = models.BooleanField(_("verificado"), default=False)
    draft_year = models.IntegerField(_("año del draft"), null=True, blank=True)
    pronunciation = models.CharField(_("pronunciación"), max_length=255, blank=True, null=True)
    name_first_last = models.CharField(_("nombre-apellido"), max_length=100)
    name_slug = models.CharField(_("slug nombre"), max_length=100)
    first_last_name = models.CharField(_("nombre y apellido"), max_length=100, blank=True, null=True)
    last_first_name = models.CharField(_("apellido, nombre"), max_length=100, blank=True, null=True)
    last_init_name = models.CharField(_("apellido, inicial"), max_length=100, blank=True, null=True)
    init_last_name = models.CharField(_("inicial apellido"), max_length=100, blank=True, null=True)
    full_fml_name = models.CharField(_("nombre completo FML"), max_length=100, blank=True, null=True)
    full_lfm_name = models.CharField(_("nombre completo LFM"), max_length=100, blank=True, null=True)
    mlb_debut_date = models.DateField(_("debut MLB"), null=True, blank=True)
    bat_side = models.CharField(_("lado bateo"), max_length=1, blank=True, null=True)
    pitch_hand = models.CharField(_("mano lanzamiento"), max_length=1, blank=True, null=True)
    strike_zone_top = models.FloatField(_("zona de strike superior"), null=True, blank=True)
    strike_zone_bottom = models.FloatField(_("zona de strike inferior"), null=True, blank=True)

    class Meta:
        verbose_name = _("Persona")
        verbose_name_plural = _("Personas")
        db_table = "persona"

    def __str__(self):
        return self.full_name

class Job(BaseModel):
    """Modelo para trabajos/roles en equipos"""
    id = models.IntegerField(primary_key=True, verbose_name=_("ID"))
    person = models.ForeignKey(Person, on_delete=models.CASCADE, related_name='trabajos', verbose_name=_("persona"))
    team = models.ForeignKey(Team, on_delete=models.CASCADE, related_name='trabajos', verbose_name=_("equipo"))
    title = models.CharField(_("título"), max_length=100)
    job_type = models.CharField(_("tipo de trabajo"), max_length=50)
    start_date = models.DateField(_("fecha inicio"), null=True, blank=True)
    end_date = models.DateField(_("fecha fin"), null=True, blank=True)
    is_current = models.BooleanField(_("actual"), default=True)

    class Meta:
        verbose_name = _("Trabajo")
        verbose_name_plural = _("Trabajos")
        db_table = "trabajo"

    def __str__(self):
        return f"{self.person} - {self.title} ({self.team})"


class Award(BaseModel):
    id = models.CharField(primary_key=True, max_length=50, verbose_name=_("ID"))  # <--- Cambiar a CharField
    name = models.CharField(_("nombre"), max_length=200)
    description = models.TextField(_("descripción"), blank=True, null=True)       # <--- Permitir nulos
    sport = models.ForeignKey(Sport, on_delete=models.SET_NULL, null=True, blank=True,
                            related_name='premios', verbose_name=_("deporte"))
    season = models.ForeignKey(Season, on_delete=models.SET_NULL, null=True, blank=True,
                            related_name='premios', verbose_name=_("temporada"))


    class Meta:
        verbose_name = _("Premio")
        verbose_name_plural = _("Premios")
        db_table = "premio"

    def __str__(self):
        return f"{self.name} ({self.season})"


class AwardRecipient(BaseModel):
    """Modelo para ganadores de premios"""
    id = models.IntegerField(primary_key=True, verbose_name=_("ID"))
    award = models.ForeignKey(Award, on_delete=models.CASCADE, related_name='ganadores', verbose_name=_("premio"))
    person = models.ForeignKey(Person, on_delete=models.SET_NULL, null=True, blank=True,
                               related_name='premios', verbose_name=_("persona"))
    team = models.ForeignKey(Team, on_delete=models.SET_NULL, null=True, blank=True,
                             related_name='premios', verbose_name=_("equipo"))
    notes = models.TextField(_("notas"), blank=True)
    votes = models.IntegerField(_("votos"), null=True, blank=True)

    class Meta:
        verbose_name = _("Ganador de premio")
        verbose_name_plural = _("Ganadores de premios")
        db_table = "ganador_premio"

    def __str__(self):
        return f"{self.person} - {self.award}"


class Stats(BaseModel):
    """Modelo para estadísticas"""
    id = models.IntegerField(primary_key=True, verbose_name=_("ID"))
    person = models.ForeignKey(Person, on_delete=models.CASCADE, related_name='estadisticas', verbose_name=_("persona"))
    team = models.ForeignKey(
    Team,
    on_delete=models.CASCADE,
    related_name='estadisticas',
    verbose_name=_("equipo"),
    null=True,
    blank=True
)
    season = models.ForeignKey(Season, on_delete=models.CASCADE, related_name='estadisticas', verbose_name=_("temporada"))
    game_type = models.CharField(_("tipo de juego"), max_length=1)
    stats_type = models.CharField(_("tipo de estadística"), max_length=50)
    stats_group = models.CharField(_("grupo"), max_length=50)
    stats = models.JSONField(_("estadísticas"), default=dict)
    splits = models.JSONField(_("divisiones"), default=dict)

    class Meta:
        unique_together = ('person', 'team', 'season', 'game_type', 'stats_type')
        verbose_name = _("Estadística")
        verbose_name_plural = _("Estadísticas")
        db_table = "estadistica"

    def __str__(self):
        return f"{self.person} - {self.team} ({self.season})"


class Transaction(BaseModel):
    """Modelo para transacciones"""
    id = models.IntegerField(primary_key=True, verbose_name=_("ID"))
    type = models.CharField(_("tipo"), max_length=50)
    date = models.DateTimeField(_("fecha"), null=True, blank=True)
    effective_date = models.DateField(_("fecha efectiva"))
    resolution_date = models.DateField(_("fecha resolución"), null=True, blank=True)
    person = models.ForeignKey(Person, on_delete=models.CASCADE, related_name='transacciones', verbose_name=_("persona"), null=True, blank=True)
    from_team = models.ForeignKey(Team, on_delete=models.SET_NULL, null=True, blank=True,
                                  related_name='transacciones_origen', verbose_name=_("desde equipo"))
    to_team = models.ForeignKey(Team, on_delete=models.SET_NULL, null=True, blank=True,
                                related_name='transacciones_destino', verbose_name=_("a equipo"))
    description = models.TextField(_("descripción"))
    status = models.CharField(_("estado"), max_length=50, null=True, blank=True)


    class Meta:
        verbose_name = _("Transacción")
        verbose_name_plural = _("Transacciones")
        db_table = "transaccion"

    def __str__(self):
        return f"{self.type} - {self.person} ({self.date})"


class Attendance(BaseModel):
    """Modelo para asistencia a juegos"""
    id = models.IntegerField(primary_key=True, verbose_name=_("ID"))
    game = models.OneToOneField(Game, on_delete=models.CASCADE, related_name='asistencia', verbose_name=_("juego"))
    total = models.IntegerField(_("total"), null=True, blank=True)
    paid = models.IntegerField(_("pagados"), null=True, blank=True)
    complimentary = models.IntegerField(_("cortesía"), null=True, blank=True)
    notes = models.TextField(_("notas"), blank=True)

    class Meta:
        verbose_name = _("Asistencia")
        verbose_name_plural = _("Asistencias")
        db_table = "asistencia"

    def __str__(self):
        return f"{self.game} - {self.total}"


class HomeRunDerby(BaseModel):
    """Modelo para el Derby de Home Runs"""
    id = models.IntegerField(primary_key=True, verbose_name=_("ID"))
    season = models.ForeignKey(Season, on_delete=models.CASCADE, related_name='derbys', verbose_name=_("temporada"))
    venue = models.ForeignKey(Venue, on_delete=models.CASCADE, related_name='derbys', verbose_name=_("estadio"))
    date = models.DateTimeField(_("fecha"))
    round = models.IntegerField(_("ronda"))
    batter = models.ForeignKey(Person, on_delete=models.CASCADE, related_name='derbys_bateador', verbose_name=_("bateador"))
    pitcher = models.ForeignKey(Person, on_delete=models.CASCADE, related_name='derbys_lanzador', verbose_name=_("lanzador"))
    home_runs = models.IntegerField(_("jonrones"))
    score = models.IntegerField(_("puntuación"))
    time_remaining = models.IntegerField(_("tiempo restante"))
    bonus_time = models.IntegerField(_("tiempo extra"))

    class Meta:
        verbose_name = _("Derby de Jonrones")
        verbose_name_plural = _("Derbys de Jonrones")
        db_table = "derby_jonrones"

    def __str__(self):
        return f"{self.batter} - Ronda {self.round} ({self.season})"


class Draft(BaseModel):
    """Modelo para draft"""
    id = models.IntegerField(primary_key=True, verbose_name=_("ID"))
    year = models.IntegerField(_("año"))
    round_number = models.IntegerField(_("ronda"))
    pick_number = models.IntegerField(_("selección"))
    draft_type = models.CharField(_("tipo de draft"), max_length=50)
    description = models.TextField(_("descripción"), blank=True)
    is_competitive_balance_pick = models.BooleanField(_("selección balance competitivo"), default=False)
    is_prospect_list_pick = models.BooleanField(_("selección lista prospectos"), default=False)

    class Meta:
        verbose_name = _("Draft")
        verbose_name_plural = _("Drafts")
        db_table = "draft"

    def __str__(self):
        return f"Draft {self.year} - Ronda {self.round_number}"


class DraftPick(BaseModel):
    """Modelo para selecciones del draft"""
    id = models.IntegerField(primary_key=True, verbose_name=_("ID"))
    draft = models.ForeignKey(Draft, on_delete=models.CASCADE, related_name='selecciones', verbose_name=_("draft"))
    person = models.ForeignKey(Person, on_delete=models.CASCADE, related_name='selecciones_draft', verbose_name=_("persona"))
    team = models.ForeignKey(Team, on_delete=models.CASCADE, related_name='selecciones_draft', verbose_name=_("equipo"))
    round = models.IntegerField(_("ronda"))
    pick_number = models.IntegerField(_("número de selección"))
    rank = models.IntegerField(_("ranking"), null=True, blank=True)
    scouting_report = models.TextField(_("informe de scouting"), blank=True)
    signing_bonus = models.DecimalField(_("bono de firma"), max_digits=10, decimal_places=2, null=True, blank=True)
    school = models.CharField(_("escuela"), max_length=100, blank=True)
    state = models.CharField(_("estado"), max_length=50, blank=True)
    country = models.CharField(_("país"), max_length=50, blank=True)

    class Meta:
        verbose_name = _("Selección de Draft")
        verbose_name_plural = _("Selecciones de Draft")
        db_table = "seleccion_draft"

    def __str__(self):
        return f"{self.person} - Ronda {self.round} Pick {self.pick_number}"


class Standing(BaseModel):
    """Modelo para posiciones en la tabla"""
    id = models.IntegerField(primary_key=True, verbose_name=_("ID"))
    team = models.ForeignKey(Team, on_delete=models.CASCADE, related_name='posiciones', verbose_name=_("equipo"))
    season = models.ForeignKey(Season, on_delete=models.CASCADE, related_name='posiciones', verbose_name=_("temporada"))
    division = models.ForeignKey(Division, on_delete=models.CASCADE, related_name='posiciones', verbose_name=_("división"))
    rank = models.IntegerField(_("ranking"))
    games_played = models.IntegerField(_("juegos jugados"))
    wins = models.IntegerField(_("victorias"))
    losses = models.IntegerField(_("derrotas"))
    pct = models.DecimalField(_("porcentaje"), max_digits=4, decimal_places=3)
    games_back = models.DecimalField(_("juegos detrás"), max_digits=4, decimal_places=1)
    wild_card_games_back = models.DecimalField(_("wild card detrás"), max_digits=4, decimal_places=1, null=True, blank=True)
    last_ten = models.CharField(_("últimos 10"), max_length=10)
    streak = models.CharField(_("racha"), max_length=10)
    runs_scored = models.IntegerField(_("carreras anotadas"))
    runs_allowed = models.IntegerField(_("carreras permitidas"))
    run_differential = models.IntegerField(_("diferencia de carreras"))
    home_wins = models.IntegerField(_("victorias casa"))
    home_losses = models.IntegerField(_("derrotas casa"))
    away_wins = models.IntegerField(_("victorias visitante"))
    away_losses = models.IntegerField(_("derrotas visitante"))
    extra_inning_wins = models.IntegerField(_("victorias extra innings"))
    extra_inning_losses = models.IntegerField(_("derrotas extra innings"))
    one_run_wins = models.IntegerField(_("victorias por 1 carrera"))
    one_run_losses = models.IntegerField(_("derrotas por 1 carrera"))
    day_wins = models.IntegerField(_("victorias día"))
    day_losses = models.IntegerField(_("derrotas día"))
    night_wins = models.IntegerField(_("victorias noche"))
    night_losses = models.IntegerField(_("derrotas noche"))
    grass_wins = models.IntegerField(_("victorias césped"))
    grass_losses = models.IntegerField(_("derrotas césped"))
    turf_wins = models.IntegerField(_("victorias sintético"))
    turf_losses = models.IntegerField(_("derrotas sintético"))
    division_wins = models.IntegerField(_("victorias división"))
    division_losses = models.IntegerField(_("derrotas división"))
    league_wins = models.IntegerField(_("victorias liga"))
    league_losses = models.IntegerField(_("derrotas liga"))
    interleague_wins = models.IntegerField(_("victorias interliga"))
    interleague_losses = models.IntegerField(_("derrotas interliga"))

    class Meta:
        unique_together = ('team', 'season', 'division')
        verbose_name = _("Posición")
        verbose_name_plural = _("Posiciones")
        db_table = "posicion_tabla"

    def __str__(self):
        return f"{self.team} - {self.season} ({self.rank})"
