from django.db import models
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.utils import timezone


def validate_positive(value):
    if value <= 0:
        raise ValidationError('El valor debe ser positivo.')

def validate_future_date(value):
    if value < timezone.now():
        raise ValidationError('La fecha debe ser en el futuro.')


class Guild(models.Model):
    FACTION_CHOICES = [
        ('alliance', 'Alianza'),
        ('horde', 'Horda'),
    ]
    REALM_CHOICES = [
        ('pvp', 'PvP'),
        ('pve', 'PvE'),
        ('rp', 'RP'),
        ('rppvp', 'RP-PvP'),
    ]

    name = models.CharField(max_length=100, unique=True)
    faction = models.CharField(max_length=10, choices=FACTION_CHOICES)
    realm_type = models.CharField(max_length=10, choices=REALM_CHOICES, default='pve')
    description = models.TextField(max_length=1000, blank=True)
    max_members = models.IntegerField(default=500)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='guilds_created')
    created_at = models.DateTimeField(auto_now_add=True)
    logo = models.ImageField(upload_to='guild_logos/', null=True, blank=True)

    def clean(self):
        if self.name and len(self.name) < 3:
            raise ValidationError({'name': 'El nombre de la hermandad debe tener al menos 3 caracteres.'})
        if self.max_members < 1 or self.max_members > 1000:
            raise ValidationError({'max_members': 'El número máximo de miembros debe estar entre 1 y 1000.'})
        if self.description and len(self.description) < 10:
            raise ValidationError({'description': 'La descripción debe tener al menos 10 caracteres.'})

    def __str__(self):
        return f"{self.name} ({self.get_faction_display()})"

    class Meta:
        ordering = ['name']
        verbose_name = 'Hermandad'
        verbose_name_plural = 'Hermandades'


class Character(models.Model):
    RACE_CHOICES = [
        ('human', 'Humano'),
        ('dwarf', 'Enano'),
        ('gnome', 'Gnomo'),
        ('night_elf', 'Elfo de la Noche'),
        ('draenei', 'Draenei'),
        ('worgen', 'Huargen'),
        ('orc', 'Orco'),
        ('troll', 'Troll'),
        ('tauren', 'Tauren'),
        ('undead', 'No-Muerto'),
        ('blood_elf', 'Elfo de Sangre'),
        ('goblin', 'Goblin'),
    ]
    CLASS_CHOICES = [
        ('warrior', 'Guerrero'),
        ('paladin', 'Paladín'),
        ('hunter', 'Cazador'),
        ('rogue', 'Pícaro'),
        ('priest', 'Sacerdote'),
        ('shaman', 'Chamán'),
        ('mage', 'Mago'),
        ('warlock', 'Brujo'),
        ('druid', 'Druida'),
        ('death_knight', 'Caballero de la Muerte'),
    ]
    ROLE_CHOICES = [
        ('tank', 'Tanque'),
        ('healer', 'Sanador'),
        ('dps', 'DPS'),
    ]

    name = models.CharField(max_length=50)
    race = models.CharField(max_length=20, choices=RACE_CHOICES)
    character_class = models.CharField(max_length=20, choices=CLASS_CHOICES)
    level = models.IntegerField(default=1)
    item_level = models.IntegerField(default=0)
    role = models.CharField(max_length=10, choices=ROLE_CHOICES)
    guild = models.ForeignKey(Guild, on_delete=models.SET_NULL, null=True, blank=True, related_name='members')
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='characters')
    biography = models.TextField(max_length=2000, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def clean(self):
        if self.level < 1 or self.level > 80:
            raise ValidationError({'level': 'El nivel debe estar entre 1 y 80.'})
        if self.item_level < 0 or self.item_level > 700:
            raise ValidationError({'item_level': 'El nivel de objeto debe estar entre 0 y 700.'})
        if self.name and len(self.name) < 2:
            raise ValidationError({'name': 'El nombre del personaje debe tener al menos 2 caracteres.'})
        # Validate race/faction consistency with guild
        alliance_races = ['human', 'dwarf', 'gnome', 'night_elf', 'draenei', 'worgen']
        horde_races = ['orc', 'troll', 'tauren', 'undead', 'blood_elf', 'goblin']
        if self.guild:
            if self.guild.faction == 'alliance' and self.race in horde_races:
                raise ValidationError({'race': 'Un personaje de Horda no puede unirse a una hermandad de Alianza.'})
            if self.guild.faction == 'horde' and self.race in alliance_races:
                raise ValidationError({'race': 'Un personaje de Alianza no puede unirse a una hermandad de Horda.'})

    def __str__(self):
        return f"{self.name} - {self.get_character_class_display()} Nv.{self.level}"

    class Meta:
        ordering = ['-level', 'name']
        verbose_name = 'Personaje'
        verbose_name_plural = 'Personajes'


class Raid(models.Model):
    DIFFICULTY_CHOICES = [
        ('lfr', 'Buscador de Banda'),
        ('normal', 'Normal'),
        ('heroic', 'Heroico'),
        ('mythic', 'Mítico'),
    ]
    INSTANCE_CHOICES = [
        ('molten_core', 'Monte Igneo'),
        ('blackwing_lair', 'Guarida Alafuego'),
        ('ahn_qiraj', "Templo de Ahn'Qiraj"),
        ('naxxramas', 'Naxxramas'),
        ('karazhan', 'Karazhan'),
        ('black_temple', 'Templo Oscuro'),
        ('ulduar', 'Ulduar'),
        ('icc', 'Ciudadela de la Corona de Hielo'),
        ('firelands', 'Tierras de Fuego'),
        ('dragon_soul', 'Alma de Dragón'),
    ]

    name = models.CharField(max_length=100)
    instance = models.CharField(max_length=30, choices=INSTANCE_CHOICES)
    difficulty = models.CharField(max_length=10, choices=DIFFICULTY_CHOICES)
    guild = models.ForeignKey(Guild, on_delete=models.CASCADE, related_name='raids')
    scheduled_date = models.DateTimeField()
    max_players = models.IntegerField(default=25)
    description = models.TextField(max_length=500, blank=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='raids_created')
    created_at = models.DateTimeField(auto_now_add=True)

    def clean(self):
        if self.max_players < 10 or self.max_players > 40:
            raise ValidationError({'max_players': 'El número de jugadores debe estar entre 10 y 40.'})
        if self.scheduled_date and self.scheduled_date < timezone.now():
            raise ValidationError({'scheduled_date': 'La fecha de la banda debe ser en el futuro.'})
        if self.name and len(self.name) < 3:
            raise ValidationError({'name': 'El nombre de la banda debe tener al menos 3 caracteres.'})
        if self.difficulty == 'mythic' and self.max_players != 20:
            raise ValidationError({'max_players': 'Las bandas míticas siempre tienen exactamente 20 jugadores.'})

    def __str__(self):
        return f"{self.name} - {self.get_instance_display()} ({self.get_difficulty_display()})"

    class Meta:
        ordering = ['scheduled_date']
        verbose_name = 'Banda'
        verbose_name_plural = 'Bandas'


class RaidSignup(models.Model):
    STATUS_CHOICES = [
        ('confirmed', 'Confirmado'),
        ('tentative', 'Tentativo'),
        ('declined', 'Declinado'),
    ]

    raid = models.ForeignKey(Raid, on_delete=models.CASCADE, related_name='signups')
    character = models.ForeignKey(Character, on_delete=models.CASCADE, related_name='raid_signups')
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='tentative')
    note = models.CharField(max_length=200, blank=True)
    signed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('raid', 'character')
        ordering = ['signed_at']
        verbose_name = 'Inscripción de Banda'
        verbose_name_plural = 'Inscripciones de Banda'

    def clean(self):
        if self.character and self.raid:
            # Check character is in the same guild as the raid
            if self.character.guild != self.raid.guild:
                raise ValidationError('El personaje debe pertenecer a la hermandad organizadora de la banda.')
            # Check raid is not full
            if self.status == 'confirmed':
                current_confirmed = RaidSignup.objects.filter(
                    raid=self.raid, status='confirmed'
                ).exclude(pk=self.pk).count()
                if current_confirmed >= self.raid.max_players:
                    raise ValidationError('La banda ya está llena.')
        if self.note and len(self.note) > 200:
            raise ValidationError({'note': 'La nota no puede superar los 200 caracteres.'})

    def __str__(self):
        return f"{self.character.name} -> {self.raid.name} ({self.get_status_display()})"
