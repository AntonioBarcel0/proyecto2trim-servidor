from django.conf import settings
import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name='Guild',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(max_length=100, unique=True)),
                ('faction', models.CharField(choices=[('alliance', 'Alianza'), ('horde', 'Horda')], max_length=10)),
                ('realm_type', models.CharField(choices=[('pvp', 'PvP'), ('pve', 'PvE'), ('rp', 'RP'), ('rppvp', 'RP-PvP')], default='pve', max_length=10)),
                ('description', models.TextField(blank=True, max_length=1000)),
                ('max_members', models.IntegerField(default=500)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('logo', models.ImageField(blank=True, null=True, upload_to='guild_logos/')),
                ('created_by', models.ForeignKey(null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='guilds_created', to=settings.AUTH_USER_MODEL)),
            ],
            options={
                'verbose_name': 'Hermandad',
                'verbose_name_plural': 'Hermandades',
                'ordering': ['name'],
            },
        ),
        migrations.CreateModel(
            name='Character',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(max_length=50)),
                ('race', models.CharField(choices=[('human', 'Humano'), ('dwarf', 'Enano'), ('gnome', 'Gnomo'), ('night_elf', 'Elfo de la Noche'), ('draenei', 'Draenei'), ('worgen', 'Huargen'), ('orc', 'Orco'), ('troll', 'Troll'), ('tauren', 'Tauren'), ('undead', 'No-Muerto'), ('blood_elf', 'Elfo de Sangre'), ('goblin', 'Goblin')], max_length=20)),
                ('character_class', models.CharField(choices=[('warrior', 'Guerrero'), ('paladin', 'Paladín'), ('hunter', 'Cazador'), ('rogue', 'Pícaro'), ('priest', 'Sacerdote'), ('shaman', 'Chamán'), ('mage', 'Mago'), ('warlock', 'Brujo'), ('druid', 'Druida'), ('death_knight', 'Caballero de la Muerte')], max_length=20)),
                ('level', models.IntegerField(default=1)),
                ('item_level', models.IntegerField(default=0)),
                ('role', models.CharField(choices=[('tank', 'Tanque'), ('healer', 'Sanador'), ('dps', 'DPS')], max_length=10)),
                ('biography', models.TextField(blank=True, max_length=2000)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('guild', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='members', to='wowapp.guild')),
                ('owner', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='characters', to=settings.AUTH_USER_MODEL)),
            ],
            options={
                'verbose_name': 'Personaje',
                'verbose_name_plural': 'Personajes',
                'ordering': ['-level', 'name'],
            },
        ),
        migrations.CreateModel(
            name='Raid',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(max_length=100)),
                ('instance', models.CharField(choices=[('molten_core', 'Monte Igneo'), ('blackwing_lair', 'Guarida Alafuego'), ('ahn_qiraj', "Templo de Ahn'Qiraj"), ('naxxramas', 'Naxxramas'), ('karazhan', 'Karazhan'), ('black_temple', 'Templo Oscuro'), ('ulduar', 'Ulduar'), ('icc', 'Ciudadela de la Corona de Hielo'), ('firelands', 'Tierras de Fuego'), ('dragon_soul', 'Alma de Dragón')], max_length=30)),
                ('difficulty', models.CharField(choices=[('lfr', 'Buscador de Banda'), ('normal', 'Normal'), ('heroic', 'Heroico'), ('mythic', 'Mítico')], max_length=10)),
                ('scheduled_date', models.DateTimeField()),
                ('max_players', models.IntegerField(default=25)),
                ('description', models.TextField(blank=True, max_length=500)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('created_by', models.ForeignKey(null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='raids_created', to=settings.AUTH_USER_MODEL)),
                ('guild', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='raids', to='wowapp.guild')),
            ],
            options={
                'verbose_name': 'Banda',
                'verbose_name_plural': 'Bandas',
                'ordering': ['scheduled_date'],
            },
        ),
        migrations.CreateModel(
            name='RaidSignup',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('status', models.CharField(choices=[('confirmed', 'Confirmado'), ('tentative', 'Tentativo'), ('declined', 'Declinado')], default='tentative', max_length=10)),
                ('note', models.CharField(blank=True, max_length=200)),
                ('signed_at', models.DateTimeField(auto_now_add=True)),
                ('character', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='raid_signups', to='wowapp.character')),
                ('raid', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='signups', to='wowapp.raid')),
            ],
            options={
                'verbose_name': 'Inscripción de Banda',
                'verbose_name_plural': 'Inscripciones de Banda',
                'ordering': ['signed_at'],
                'unique_together': {('raid', 'character')},
            },
        ),
    ]
