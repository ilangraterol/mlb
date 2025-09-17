from django.contrib import admin
from . import models

# ============================================================
# Configuración de la administración de Django para MLB Stats
# ============================================================

# ----- Deportes y competiciones -----
@admin.register(models.Sport)
class SportAdmin(admin.ModelAdmin):
    """Admin para deportes (MLB, MiLB, etc.)"""
    list_display = ("id", "name", "code")
    search_fields = ("name", "code")


@admin.register(models.League)
class LeagueAdmin(admin.ModelAdmin):
    """Admin para ligas"""
    list_display = ("id", "name", "sport")
    list_filter = ("sport",)
    search_fields = ("name",)


@admin.register(models.Conference)
class ConferenceAdmin(admin.ModelAdmin):
    """Admin para conferencias"""
    list_display = ("id", "name", "league")
    list_filter = ("league",)
    search_fields = ("name",)


@admin.register(models.Division)
class DivisionAdmin(admin.ModelAdmin):
    """Admin para divisiones"""
    list_display = ("id", "name", "league", "conference")
    list_filter = ("league", "conference")
    search_fields = ("name",)


# ----- Estadios y equipos -----
@admin.register(models.Venue)
class VenueAdmin(admin.ModelAdmin):
    """Admin para estadios"""
    list_display = ("id", "name", "link", "active", "season")
    list_filter = ("active", "season")
    search_fields = ("name", "link")


@admin.register(models.Team)
class TeamAdmin(admin.ModelAdmin):
    """Admin para equipos"""
    list_display = ("id", "name", "abbreviation", "league", "division", "active")
    list_filter = ("league", "division", "active")
    search_fields = ("name", "abbreviation", "team_name", "location_name")


# ----- Posiciones y personas -----
@admin.register(models.Position)
class PositionAdmin(admin.ModelAdmin):
    """Admin para posiciones"""
    list_display = ("name", "type", "abbreviation", "code")
    search_fields = ("name", "abbreviation", "code")


@admin.register(models.Person)
class PersonAdmin(admin.ModelAdmin):
    """Admin para personas (jugadores, managers, etc.)"""
    list_display = ("id", "full_name", "primary_number", "birth_country", "active", "is_player")
    list_filter = ("active", "is_player", "birth_country")
    search_fields = ("full_name", "first_name", "last_name")


@admin.register(models.Job)
class JobAdmin(admin.ModelAdmin):
    """Admin para trabajos/roles en equipos"""
    list_display = ("id", "person", "team", "title", "job_type", "is_current")
    list_filter = ("team", "job_type", "is_current")
    search_fields = ("title", "person__full_name", "team__name")


# ----- Temporadas y juegos -----
@admin.register(models.Season)
class SeasonAdmin(admin.ModelAdmin):
    """Admin para temporadas"""
    list_display = ("season_id", "regular_season_start_date", "regular_season_end_date")
    # list_filter = ("season_type",)
    search_fields = ("season_id",)


@admin.register(models.Game)
class GameAdmin(admin.ModelAdmin):
    """Admin para juegos"""
    list_display = ("id", "date", "home_team", "away_team", "season", "status")
    list_filter = ("season", "status", "day_night")
    search_fields = ("home_team__name", "away_team__name", "series_description")


@admin.register(models.Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    """Admin para asistencia"""
    list_display = ("id", "game", "total", "paid", "complimentary")
    search_fields = ("game__id",)


# ----- Premios -----
@admin.register(models.Award)
class AwardAdmin(admin.ModelAdmin):
    """Admin para premios"""
    list_display = ("id", "name", "sport", "season")
    list_filter = ("sport", "season")
    search_fields = ("name",)


@admin.register(models.AwardRecipient)
class AwardRecipientAdmin(admin.ModelAdmin):
    """Admin para ganadores de premios"""
    list_display = ("id", "award", "person", "team", "votes")
    list_filter = ("award", "team")
    search_fields = ("person__full_name", "award__name")


# ----- Estadísticas -----
@admin.register(models.Stats)
class StatsAdmin(admin.ModelAdmin):
    """Admin para estadísticas"""
    list_display = ("id", "person", "team", "season", "game_type", "stats_type")
    list_filter = ("season", "team", "stats_type", "game_type")
    search_fields = ("person__full_name", "team__name")


# ----- Transacciones -----
@admin.register(models.Transaction)
class TransactionAdmin(admin.ModelAdmin):
    """Admin para transacciones"""
    list_display = ("id", "type", "date", "person", "from_team", "to_team", "status")
    list_filter = ("type", "status", "from_team", "to_team")
    search_fields = ("person__full_name", "description")


# ----- Eventos especiales -----
@admin.register(models.HomeRunDerby)
class HomeRunDerbyAdmin(admin.ModelAdmin):
    """Admin para Home Run Derby"""
    list_display = ("id", "season", "venue", "date", "batter", "pitcher", "home_runs", "score")
    list_filter = ("season", "venue")
    search_fields = ("batter__full_name", "pitcher__full_name")


# ----- Draft -----
@admin.register(models.Draft)
class DraftAdmin(admin.ModelAdmin):
    """Admin para draft"""
    list_display = ("id", "year", "round_number", "pick_number", "draft_type")
    list_filter = ("year", "draft_type")
    search_fields = ("description",)


@admin.register(models.DraftPick)
class DraftPickAdmin(admin.ModelAdmin):
    """Admin para selecciones del draft"""
    list_display = ("id", "draft", "person", "team", "round", "pick_number", "signing_bonus")
    list_filter = ("draft", "team", "round")
    search_fields = ("person__full_name", "team__name")


# ----- Standings -----
@admin.register(models.Standing)
class StandingAdmin(admin.ModelAdmin):
    """Admin para posiciones en la tabla"""
    list_display = ("id", "team", "season", "division", "rank", "wins", "losses", "pct")
    list_filter = ("season", "division", "team")
    search_fields = ("team__name",)
