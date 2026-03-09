import django_filters
from django import forms
from .models import Character, Guild, Raid


class CharacterFilter(django_filters.FilterSet):
    name = django_filters.CharFilter(lookup_expr='icontains', label='Nombre')
    race = django_filters.ChoiceFilter(choices=Character.RACE_CHOICES, label='Raza')
    character_class = django_filters.ChoiceFilter(choices=Character.CLASS_CHOICES, label='Clase')
    role = django_filters.ChoiceFilter(choices=Character.ROLE_CHOICES, label='Rol')
    level_min = django_filters.NumberFilter(field_name='level', lookup_expr='gte', label='Nivel mínimo')
    level_max = django_filters.NumberFilter(field_name='level', lookup_expr='lte', label='Nivel máximo')
    ordering = django_filters.OrderingFilter(
        fields=(
            ('name', 'name'),
            ('level', 'level'),
            ('item_level', 'item_level'),
        ),
        label='Ordenar por'
    )

    class Meta:
        model = Character
        fields = ['name', 'race', 'character_class', 'role', 'level_min', 'level_max']


class GuildFilter(django_filters.FilterSet):
    name = django_filters.CharFilter(lookup_expr='icontains', label='Nombre')
    faction = django_filters.ChoiceFilter(choices=Guild.FACTION_CHOICES, label='Facción')
    ordering = django_filters.OrderingFilter(
        fields=(
            ('name', 'name'),
            ('created_at', 'created_at'),
        ),
        label='Ordenar por'
    )

    class Meta:
        model = Guild
        fields = ['name', 'faction']


class RaidFilter(django_filters.FilterSet):
    name = django_filters.CharFilter(lookup_expr='icontains', label='Nombre')
    difficulty = django_filters.ChoiceFilter(choices=Raid.DIFFICULTY_CHOICES, label='Dificultad')
    ordering = django_filters.OrderingFilter(
        fields=(
            ('name', 'name'),
            ('scheduled_date', 'scheduled_date'),
        ),
        label='Ordenar por'
    )

    class Meta:
        model = Raid
        fields = ['name', 'difficulty']
