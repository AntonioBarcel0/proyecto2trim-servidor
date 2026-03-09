from django.contrib import admin
from .models import Guild, Character, Raid, RaidSignup


@admin.register(Guild)
class GuildAdmin(admin.ModelAdmin):
    list_display = ('name', 'faction', 'realm_type', 'max_members', 'created_by', 'created_at')
    list_filter = ('faction', 'realm_type')
    search_fields = ('name', 'description')
    ordering = ('name',)


@admin.register(Character)
class CharacterAdmin(admin.ModelAdmin):
    list_display = ('name', 'character_class', 'race', 'level', 'item_level', 'role', 'guild', 'owner')
    list_filter = ('character_class', 'race', 'role', 'guild')
    search_fields = ('name', 'biography')
    ordering = ('-level', 'name')


@admin.register(Raid)
class RaidAdmin(admin.ModelAdmin):
    list_display = ('name', 'instance', 'difficulty', 'guild', 'scheduled_date', 'max_players', 'created_by')
    list_filter = ('difficulty', 'instance', 'guild')
    search_fields = ('name', 'description')
    ordering = ('scheduled_date',)


@admin.register(RaidSignup)
class RaidSignupAdmin(admin.ModelAdmin):
    list_display = ('character', 'raid', 'status', 'signed_at')
    list_filter = ('status', 'raid')
    search_fields = ('character__name', 'raid__name', 'note')
    ordering = ('signed_at',)
