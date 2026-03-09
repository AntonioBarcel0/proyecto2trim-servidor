from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.urls import reverse
from django.utils import timezone
from datetime import timedelta
from .models import Guild, Character, Raid, RaidSignup
from .forms import GuildForm, CharacterForm, RaidForm, RaidSignupForm


# ============================================================
# Helper functions
# ============================================================

def create_user(username='testuser', password='testpass123', email='test@example.com'):
    return User.objects.create_user(username=username, password=password, email=email)


def create_guild(name='Los Caballeros', faction='alliance', created_by=None):
    guild = Guild(
        name=name,
        faction=faction,
        realm_type='pve',
        max_members=100,
        description='Una hermandad de prueba épica',
    )
    if created_by:
        guild.created_by = created_by
    guild.save()
    return guild


def create_character(owner, name='Arthas', race='human', character_class='warrior',
                     level=60, item_level=200, role='tank', guild=None):
    char = Character(
        name=name,
        race=race,
        character_class=character_class,
        level=level,
        item_level=item_level,
        role=role,
        owner=owner,
        guild=guild,
    )
    char.save()
    return char


def create_raid(guild, created_by, name='Prueba Raid', instance='molten_core',
                difficulty='normal', max_players=25, days_ahead=7):
    raid = Raid(
        name=name,
        instance=instance,
        difficulty=difficulty,
        guild=guild,
        scheduled_date=timezone.now() + timedelta(days=days_ahead),
        max_players=max_players,
        created_by=created_by,
    )
    raid.save()
    return raid


# ============================================================
# MODEL TESTS
# ============================================================

class GuildTests(TestCase):

    def setUp(self):
        self.user = create_user()

    def test_guild_creation_valid(self):
        """A valid guild can be created and saved."""
        guild = Guild(
            name='Los Guardianes',
            faction='alliance',
            realm_type='pve',
            max_members=200,
            created_by=self.user,
        )
        guild.full_clean()
        guild.save()
        self.assertEqual(Guild.objects.count(), 1)
        self.assertEqual(str(guild), 'Los Guardianes (Alianza)')

    def test_guild_name_too_short(self):
        """Guild name with less than 3 characters raises ValidationError."""
        guild = Guild(name='AB', faction='alliance', max_members=100)
        with self.assertRaises(ValidationError):
            guild.full_clean()

    def test_guild_max_members_too_high(self):
        """max_members > 1000 raises ValidationError."""
        guild = Guild(name='TestGuild', faction='alliance', max_members=1001)
        with self.assertRaises(ValidationError):
            guild.full_clean()

    def test_guild_max_members_too_low(self):
        """max_members < 1 raises ValidationError."""
        guild = Guild(name='TestGuild', faction='alliance', max_members=0)
        with self.assertRaises(ValidationError):
            guild.full_clean()

    def test_guild_faction_choices(self):
        """Guild can be created with both faction choices."""
        guild_a = Guild(name='AlianceGuild', faction='alliance', max_members=100)
        guild_a.full_clean()
        guild_h = Guild(name='HordeGuild', faction='horde', max_members=100)
        guild_h.full_clean()
        self.assertEqual(guild_a.get_faction_display(), 'Alianza')
        self.assertEqual(guild_h.get_faction_display(), 'Horda')

    def test_guild_str_representation(self):
        """__str__ returns name and faction display."""
        guild = Guild(name='Hermandad de Prueba', faction='horde', max_members=100)
        self.assertEqual(str(guild), 'Hermandad de Prueba (Horda)')

    def test_guild_unique_name(self):
        """Two guilds cannot share the same name."""
        Guild.objects.create(name='UniqueGuild', faction='alliance', max_members=100)
        guild2 = Guild(name='UniqueGuild', faction='horde', max_members=100)
        with self.assertRaises(ValidationError):
            guild2.full_clean()

    def test_guild_description_too_short(self):
        """Guild description with fewer than 10 chars raises ValidationError."""
        guild = Guild(name='ValidName', faction='alliance', max_members=100, description='Short')
        with self.assertRaises(ValidationError):
            guild.full_clean()

    def test_guild_valid_max_members_boundary(self):
        """Max members of exactly 1 and 1000 are valid."""
        guild1 = Guild(name='GuildOne', faction='alliance', max_members=1)
        guild1.full_clean()
        guild2 = Guild(name='GuildTwo', faction='alliance', max_members=1000)
        guild2.full_clean()


class CharacterTests(TestCase):

    def setUp(self):
        self.user = create_user()
        self.guild_alliance = create_guild('Los Guerreros', faction='alliance', created_by=self.user)
        self.guild_horde = create_guild('Los Chamanes', faction='horde', created_by=self.user)

    def test_character_creation_valid(self):
        """A valid character can be created and saved."""
        char = Character(
            name='Arthas',
            race='human',
            character_class='warrior',
            level=60,
            item_level=200,
            role='tank',
            owner=self.user,
        )
        char.full_clean()
        char.save()
        self.assertEqual(Character.objects.count(), 1)

    def test_character_level_too_low(self):
        """Level < 1 raises ValidationError."""
        char = Character(
            name='Arthas', race='human', character_class='warrior',
            level=0, item_level=0, role='tank', owner=self.user
        )
        with self.assertRaises(ValidationError):
            char.full_clean()

    def test_character_level_too_high(self):
        """Level > 80 raises ValidationError."""
        char = Character(
            name='Arthas', race='human', character_class='warrior',
            level=81, item_level=0, role='tank', owner=self.user
        )
        with self.assertRaises(ValidationError):
            char.full_clean()

    def test_character_item_level_invalid(self):
        """item_level > 700 raises ValidationError."""
        char = Character(
            name='Arthas', race='human', character_class='warrior',
            level=60, item_level=701, role='tank', owner=self.user
        )
        with self.assertRaises(ValidationError):
            char.full_clean()

    def test_character_name_too_short(self):
        """Character name with 1 character raises ValidationError."""
        char = Character(
            name='A', race='human', character_class='warrior',
            level=60, item_level=0, role='tank', owner=self.user
        )
        with self.assertRaises(ValidationError):
            char.full_clean()

    def test_character_faction_mismatch_horde_in_alliance(self):
        """A Horde race character cannot join an Alliance guild."""
        char = Character(
            name='Thrall', race='orc', character_class='shaman',
            level=60, item_level=0, role='dps', owner=self.user,
            guild=self.guild_alliance
        )
        with self.assertRaises(ValidationError):
            char.full_clean()

    def test_character_faction_mismatch_alliance_in_horde(self):
        """An Alliance race character cannot join a Horde guild."""
        char = Character(
            name='Anduin', race='human', character_class='priest',
            level=60, item_level=0, role='healer', owner=self.user,
            guild=self.guild_horde
        )
        with self.assertRaises(ValidationError):
            char.full_clean()

    def test_character_str_representation(self):
        """__str__ returns name, class display and level."""
        char = Character(
            name='Arthas', race='human', character_class='warrior',
            level=60, item_level=0, role='tank', owner=self.user
        )
        self.assertIn('Arthas', str(char))
        self.assertIn('60', str(char))

    def test_character_valid_guild_faction_alliance(self):
        """Alliance race can join Alliance guild without error."""
        char = Character(
            name='Jaina', race='human', character_class='mage',
            level=70, item_level=300, role='dps', owner=self.user,
            guild=self.guild_alliance
        )
        char.full_clean()  # Should not raise

    def test_character_level_boundary_valid(self):
        """Level of 1 and 80 are both valid."""
        char1 = Character(
            name='Novato', race='human', character_class='warrior',
            level=1, item_level=0, role='dps', owner=self.user
        )
        char1.full_clean()
        char2 = Character(
            name='Experto', race='human', character_class='warrior',
            level=80, item_level=700, role='tank', owner=self.user
        )
        char2.full_clean()


class RaidTests(TestCase):

    def setUp(self):
        self.user = create_user()
        self.guild = create_guild('Los Dragones', created_by=self.user)

    def test_raid_creation_valid(self):
        """A valid raid can be created and saved."""
        raid = Raid(
            name='Asalto al Monte Igneo',
            instance='molten_core',
            difficulty='normal',
            guild=self.guild,
            scheduled_date=timezone.now() + timedelta(days=7),
            max_players=25,
            created_by=self.user,
        )
        raid.full_clean()
        raid.save()
        self.assertEqual(Raid.objects.count(), 1)

    def test_raid_max_players_too_low(self):
        """max_players < 10 raises ValidationError."""
        raid = Raid(
            name='Banda Test', instance='molten_core', difficulty='normal',
            guild=self.guild, scheduled_date=timezone.now() + timedelta(days=7),
            max_players=9, created_by=self.user,
        )
        with self.assertRaises(ValidationError):
            raid.full_clean()

    def test_raid_max_players_too_high(self):
        """max_players > 40 raises ValidationError."""
        raid = Raid(
            name='Banda Test', instance='molten_core', difficulty='normal',
            guild=self.guild, scheduled_date=timezone.now() + timedelta(days=7),
            max_players=41, created_by=self.user,
        )
        with self.assertRaises(ValidationError):
            raid.full_clean()

    def test_raid_past_date(self):
        """A raid scheduled in the past raises ValidationError."""
        raid = Raid(
            name='Banda Pasada', instance='molten_core', difficulty='normal',
            guild=self.guild, scheduled_date=timezone.now() - timedelta(days=1),
            max_players=25, created_by=self.user,
        )
        with self.assertRaises(ValidationError):
            raid.full_clean()

    def test_raid_mythic_wrong_size(self):
        """A Mythic raid with other than 20 players raises ValidationError."""
        raid = Raid(
            name='Mitico Test', instance='molten_core', difficulty='mythic',
            guild=self.guild, scheduled_date=timezone.now() + timedelta(days=7),
            max_players=25, created_by=self.user,
        )
        with self.assertRaises(ValidationError):
            raid.full_clean()

    def test_raid_name_too_short(self):
        """Raid name with fewer than 3 characters raises ValidationError."""
        raid = Raid(
            name='AB', instance='molten_core', difficulty='normal',
            guild=self.guild, scheduled_date=timezone.now() + timedelta(days=7),
            max_players=25, created_by=self.user,
        )
        with self.assertRaises(ValidationError):
            raid.full_clean()

    def test_raid_str_representation(self):
        """__str__ returns name, instance display and difficulty display."""
        raid = Raid(
            name='Asalto Épico', instance='molten_core', difficulty='heroic',
            guild=self.guild, scheduled_date=timezone.now() + timedelta(days=7),
            max_players=25,
        )
        result = str(raid)
        self.assertIn('Asalto Épico', result)
        self.assertIn('Monte Igneo', result)

    def test_raid_mythic_with_20_players_valid(self):
        """Mythic raid with exactly 20 players is valid."""
        raid = Raid(
            name='Mitico Valido', instance='molten_core', difficulty='mythic',
            guild=self.guild, scheduled_date=timezone.now() + timedelta(days=7),
            max_players=20, created_by=self.user,
        )
        raid.full_clean()  # Should not raise


class RaidSignupTests(TestCase):

    def setUp(self):
        self.user = create_user()
        self.guild = create_guild('Los Valientes', created_by=self.user)
        self.guild_other = create_guild('Los Rivales', faction='horde', created_by=self.user)
        self.character = create_character(
            self.user, name='Heroe', race='human', guild=self.guild
        )
        self.raid = create_raid(self.guild, self.user, name='La Gran Batalla')

    def test_signup_creation_valid(self):
        """A valid signup can be created and saved."""
        signup = RaidSignup(
            raid=self.raid,
            character=self.character,
            status='confirmed',
        )
        signup.full_clean()
        signup.save()
        self.assertEqual(RaidSignup.objects.count(), 1)

    def test_signup_wrong_guild(self):
        """Character from wrong guild cannot sign up for a raid."""
        char_other_guild = create_character(
            self.user, name='Intruso', race='orc', guild=self.guild_other
        )
        signup = RaidSignup(
            raid=self.raid,
            character=char_other_guild,
            status='tentative',
        )
        with self.assertRaises(ValidationError):
            signup.full_clean()

    def test_signup_unique_together(self):
        """Same character cannot sign up for the same raid twice."""
        RaidSignup.objects.create(
            raid=self.raid, character=self.character, status='tentative'
        )
        signup2 = RaidSignup(
            raid=self.raid, character=self.character, status='confirmed'
        )
        with self.assertRaises(Exception):  # IntegrityError or ValidationError
            signup2.validate_unique()

    def test_signup_note_too_long(self):
        """A note longer than 200 characters raises ValidationError."""
        long_note = 'x' * 201
        signup = RaidSignup(
            raid=self.raid,
            character=self.character,
            status='tentative',
            note=long_note,
        )
        with self.assertRaises(ValidationError):
            signup.full_clean()

    def test_signup_str_representation(self):
        """__str__ returns character name, raid name and status display."""
        signup = RaidSignup(
            raid=self.raid, character=self.character, status='confirmed'
        )
        result = str(signup)
        self.assertIn(self.character.name, result)
        self.assertIn(self.raid.name, result)


# ============================================================
# FORM TESTS
# ============================================================

class GuildFormTests(TestCase):

    def get_valid_data(self):
        return {
            'name': 'Los Guardianes de Azeroth',
            'faction': 'alliance',
            'realm_type': 'pve',
            'description': '',
            'max_members': 200,
        }

    def test_valid_form(self):
        """A fully valid form is valid."""
        form = GuildForm(data=self.get_valid_data())
        self.assertTrue(form.is_valid(), form.errors)

    def test_name_required(self):
        """Missing name makes the form invalid."""
        data = self.get_valid_data()
        data['name'] = ''
        form = GuildForm(data=data)
        self.assertFalse(form.is_valid())
        self.assertIn('name', form.errors)

    def test_name_too_short(self):
        """Name shorter than 3 characters is invalid."""
        data = self.get_valid_data()
        data['name'] = 'AB'
        form = GuildForm(data=data)
        self.assertFalse(form.is_valid())
        self.assertIn('name', form.errors)

    def test_faction_required(self):
        """Missing faction makes the form invalid."""
        data = self.get_valid_data()
        data['faction'] = ''
        form = GuildForm(data=data)
        self.assertFalse(form.is_valid())
        self.assertIn('faction', form.errors)

    def test_max_members_out_of_range(self):
        """max_members outside [1, 1000] is invalid."""
        data = self.get_valid_data()
        data['max_members'] = 1500
        form = GuildForm(data=data)
        self.assertFalse(form.is_valid())
        self.assertIn('max_members', form.errors)

        data['max_members'] = 0
        form = GuildForm(data=data)
        self.assertFalse(form.is_valid())
        self.assertIn('max_members', form.errors)

    def test_duplicate_name(self):
        """A guild name already in DB makes the form invalid."""
        Guild.objects.create(name='Los Guardianes de Azeroth', faction='horde', max_members=100)
        form = GuildForm(data=self.get_valid_data())
        self.assertFalse(form.is_valid())
        self.assertIn('name', form.errors)

    def test_valid_with_description(self):
        """Form is valid with a description of sufficient length."""
        data = self.get_valid_data()
        data['description'] = 'Una descripción que tiene más de 10 caracteres.'
        form = GuildForm(data=data)
        self.assertTrue(form.is_valid())


class CharacterFormTests(TestCase):

    def setUp(self):
        self.guild = Guild.objects.create(name='TestGuild', faction='alliance', max_members=100)

    def get_valid_data(self):
        return {
            'name': 'Arthas',
            'race': 'human',
            'character_class': 'warrior',
            'level': 60,
            'item_level': 200,
            'role': 'tank',
            'guild': '',
            'biography': '',
        }

    def test_valid_form(self):
        """A fully valid form is valid."""
        form = CharacterForm(data=self.get_valid_data())
        self.assertTrue(form.is_valid(), form.errors)

    def test_name_required(self):
        """Missing name makes the form invalid."""
        data = self.get_valid_data()
        data['name'] = ''
        form = CharacterForm(data=data)
        self.assertFalse(form.is_valid())
        self.assertIn('name', form.errors)

    def test_level_out_of_range(self):
        """Level outside [1, 80] is invalid."""
        data = self.get_valid_data()
        data['level'] = 81
        form = CharacterForm(data=data)
        self.assertFalse(form.is_valid())
        self.assertIn('level', form.errors)

        data['level'] = 0
        form = CharacterForm(data=data)
        self.assertFalse(form.is_valid())
        self.assertIn('level', form.errors)

    def test_item_level_invalid(self):
        """item_level outside [0, 700] is invalid."""
        data = self.get_valid_data()
        data['item_level'] = 701
        form = CharacterForm(data=data)
        self.assertFalse(form.is_valid())
        self.assertIn('item_level', form.errors)

    def test_race_required(self):
        """Missing race makes the form invalid."""
        data = self.get_valid_data()
        data['race'] = ''
        form = CharacterForm(data=data)
        self.assertFalse(form.is_valid())
        self.assertIn('race', form.errors)

    def test_class_required(self):
        """Missing character_class makes the form invalid."""
        data = self.get_valid_data()
        data['character_class'] = ''
        form = CharacterForm(data=data)
        self.assertFalse(form.is_valid())
        self.assertIn('character_class', form.errors)

    def test_name_too_short(self):
        """Name with 1 character is invalid."""
        data = self.get_valid_data()
        data['name'] = 'A'
        form = CharacterForm(data=data)
        self.assertFalse(form.is_valid())
        self.assertIn('name', form.errors)

    def test_role_required(self):
        """Missing role makes the form invalid."""
        data = self.get_valid_data()
        data['role'] = ''
        form = CharacterForm(data=data)
        self.assertFalse(form.is_valid())
        self.assertIn('role', form.errors)


class RaidFormTests(TestCase):

    def setUp(self):
        self.guild = Guild.objects.create(name='TestGuild', faction='alliance', max_members=100)
        self.future_date = (timezone.now() + timedelta(days=7)).strftime('%Y-%m-%dT%H:%M')

    def get_valid_data(self):
        return {
            'name': 'La Gran Incursión',
            'instance': 'molten_core',
            'difficulty': 'normal',
            'guild': self.guild.pk,
            'scheduled_date': self.future_date,
            'max_players': 25,
            'description': '',
        }

    def test_valid_form(self):
        """A fully valid form is valid."""
        form = RaidForm(data=self.get_valid_data())
        self.assertTrue(form.is_valid(), form.errors)

    def test_name_required(self):
        """Missing name makes the form invalid."""
        data = self.get_valid_data()
        data['name'] = ''
        form = RaidForm(data=data)
        self.assertFalse(form.is_valid())
        self.assertIn('name', form.errors)

    def test_past_date(self):
        """A date in the past makes the form invalid."""
        data = self.get_valid_data()
        data['scheduled_date'] = (timezone.now() - timedelta(days=1)).strftime('%Y-%m-%dT%H:%M')
        form = RaidForm(data=data)
        self.assertFalse(form.is_valid())
        self.assertIn('scheduled_date', form.errors)

    def test_max_players_invalid(self):
        """max_players outside [10, 40] is invalid."""
        data = self.get_valid_data()
        data['max_players'] = 9
        form = RaidForm(data=data)
        self.assertFalse(form.is_valid())
        self.assertIn('max_players', form.errors)

        data['max_players'] = 41
        form = RaidForm(data=data)
        self.assertFalse(form.is_valid())
        self.assertIn('max_players', form.errors)

    def test_mythic_wrong_size(self):
        """Mythic difficulty with max_players != 20 is invalid."""
        data = self.get_valid_data()
        data['difficulty'] = 'mythic'
        data['max_players'] = 25
        form = RaidForm(data=data)
        self.assertFalse(form.is_valid())
        self.assertIn('max_players', form.errors)

    def test_difficulty_required(self):
        """Missing difficulty makes the form invalid."""
        data = self.get_valid_data()
        data['difficulty'] = ''
        form = RaidForm(data=data)
        self.assertFalse(form.is_valid())
        self.assertIn('difficulty', form.errors)

    def test_mythic_with_20_players_valid(self):
        """Mythic difficulty with exactly 20 players is valid."""
        data = self.get_valid_data()
        data['difficulty'] = 'mythic'
        data['max_players'] = 20
        form = RaidForm(data=data)
        self.assertTrue(form.is_valid(), form.errors)


class RaidSignupFormTests(TestCase):

    def setUp(self):
        self.user = create_user()
        self.guild = create_guild('Los Elegidos', created_by=self.user)
        self.character = create_character(self.user, name='Heroe', race='human', guild=self.guild)
        self.raid = create_raid(self.guild, self.user, name='Operacion Fuego')

    def get_valid_data(self):
        return {
            'character': self.character.pk,
            'status': 'tentative',
            'note': '',
        }

    def test_valid_form(self):
        """A valid signup form is valid."""
        form = RaidSignupForm(
            data=self.get_valid_data(), user=self.user, raid=self.raid
        )
        self.assertTrue(form.is_valid(), form.errors)

    def test_character_required(self):
        """Missing character makes the form invalid."""
        data = self.get_valid_data()
        data['character'] = ''
        form = RaidSignupForm(data=data, user=self.user, raid=self.raid)
        self.assertFalse(form.is_valid())
        self.assertIn('character', form.errors)

    def test_status_required(self):
        """Missing status makes the form invalid."""
        data = self.get_valid_data()
        data['status'] = ''
        form = RaidSignupForm(data=data, user=self.user, raid=self.raid)
        self.assertFalse(form.is_valid())
        self.assertIn('status', form.errors)

    def test_note_too_long(self):
        """Note longer than 200 characters makes the form invalid."""
        data = self.get_valid_data()
        data['note'] = 'x' * 201
        form = RaidSignupForm(data=data, user=self.user, raid=self.raid)
        self.assertFalse(form.is_valid())
        self.assertIn('note', form.errors)

    def test_character_queryset_filtered(self):
        """Only characters from user belonging to raid's guild appear in queryset."""
        other_user = create_user('otheruser', email='other@example.com')
        other_char = create_character(other_user, name='Extraño', race='human', guild=self.guild)
        char_wrong_guild = create_character(
            self.user, name='SinGuild', race='human', guild=None
        )

        form = RaidSignupForm(user=self.user, raid=self.raid)
        qs = form.fields['character'].queryset
        # Should only contain chars from self.user that belong to self.guild
        self.assertIn(self.character, qs)
        self.assertNotIn(other_char, qs)
        self.assertNotIn(char_wrong_guild, qs)


# ============================================================
# VIEW TESTS
# ============================================================

class HomeViewTests(TestCase):

    def test_home_get_unauthenticated(self):
        """Home page returns 200 for unauthenticated users."""
        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'wowapp/home.html')

    def test_home_get_authenticated(self):
        """Home page returns 200 for authenticated users."""
        user = create_user()
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 200)


class GuildViewTests(TestCase):

    def setUp(self):
        self.user = create_user()
        self.user2 = create_user('otheruser', email='other@example.com')
        self.guild = create_guild('Test Guild', created_by=self.user)

    def test_guild_list_get(self):
        """Guild list returns 200 for all users."""
        response = self.client.get(reverse('guild-list'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'wowapp/guild/list.html')

    def test_guild_detail_get(self):
        """Guild detail returns 200 for all users."""
        response = self.client.get(reverse('guild-detail', kwargs={'pk': self.guild.pk}))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'wowapp/guild/detail.html')

    def test_guild_create_unauthenticated(self):
        """Unauthenticated user is redirected away from create view."""
        response = self.client.get(reverse('guild-create'))
        self.assertEqual(response.status_code, 302)
        self.assertIn('/login/', response.url)

    def test_guild_create_authenticated(self):
        """Authenticated user can access guild create view."""
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get(reverse('guild-create'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'wowapp/guild/form.html')

    def test_guild_update_unauthenticated(self):
        """Unauthenticated user is redirected from update view."""
        response = self.client.get(reverse('guild-update', kwargs={'pk': self.guild.pk}))
        self.assertEqual(response.status_code, 302)

    def test_guild_update_authenticated_creator(self):
        """Creator can access guild update view."""
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get(reverse('guild-update', kwargs={'pk': self.guild.pk}))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'wowapp/guild/form.html')

    def test_guild_delete_unauthenticated(self):
        """Unauthenticated user is redirected from delete view."""
        response = self.client.get(reverse('guild-delete', kwargs={'pk': self.guild.pk}))
        self.assertEqual(response.status_code, 302)

    def test_guild_delete_authenticated_creator(self):
        """Creator can access guild delete confirmation."""
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get(reverse('guild-delete', kwargs={'pk': self.guild.pk}))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'wowapp/guild/confirm_delete.html')

    def test_guild_create_post_valid(self):
        """Valid POST to guild-create creates a guild and redirects."""
        self.client.login(username='testuser', password='testpass123')
        data = {
            'name': 'Nueva Hermandad Epica',
            'faction': 'horde',
            'realm_type': 'pvp',
            'description': '',
            'max_members': 150,
        }
        response = self.client.post(reverse('guild-create'), data)
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Guild.objects.filter(name='Nueva Hermandad Epica').exists())

    def test_guild_update_by_non_creator_forbidden(self):
        """Non-creator user is forbidden from editing the guild."""
        self.client.login(username='otheruser', password='testpass123')
        response = self.client.get(reverse('guild-update', kwargs={'pk': self.guild.pk}))
        self.assertEqual(response.status_code, 403)


class CharacterViewTests(TestCase):

    def setUp(self):
        self.user = create_user()
        self.user2 = create_user('otheruser', email='other@example.com')
        self.character = create_character(self.user, name='Heroe')

    def test_character_list_get(self):
        """Character list returns 200 for all users."""
        response = self.client.get(reverse('character-list'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'wowapp/character/list.html')

    def test_character_detail_get(self):
        """Character detail returns 200 for all users."""
        response = self.client.get(reverse('character-detail', kwargs={'pk': self.character.pk}))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'wowapp/character/detail.html')

    def test_character_create_unauthenticated(self):
        """Unauthenticated user is redirected from character create."""
        response = self.client.get(reverse('character-create'))
        self.assertEqual(response.status_code, 302)
        self.assertIn('/login/', response.url)

    def test_character_create_authenticated(self):
        """Authenticated user can access character create view."""
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get(reverse('character-create'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'wowapp/character/form.html')

    def test_character_update_unauthenticated(self):
        """Unauthenticated user is redirected from character update."""
        response = self.client.get(reverse('character-update', kwargs={'pk': self.character.pk}))
        self.assertEqual(response.status_code, 302)

    def test_character_update_authenticated_owner(self):
        """Owner can access character update view."""
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get(reverse('character-update', kwargs={'pk': self.character.pk}))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'wowapp/character/form.html')

    def test_character_delete_unauthenticated(self):
        """Unauthenticated user is redirected from character delete."""
        response = self.client.get(reverse('character-delete', kwargs={'pk': self.character.pk}))
        self.assertEqual(response.status_code, 302)

    def test_character_delete_authenticated_owner(self):
        """Owner can access character delete confirmation."""
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get(reverse('character-delete', kwargs={'pk': self.character.pk}))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'wowapp/character/confirm_delete.html')

    def test_character_update_by_non_owner_forbidden(self):
        """Non-owner is forbidden from updating the character."""
        self.client.login(username='otheruser', password='testpass123')
        response = self.client.get(reverse('character-update', kwargs={'pk': self.character.pk}))
        self.assertEqual(response.status_code, 403)


class RaidViewTests(TestCase):

    def setUp(self):
        self.user = create_user()
        self.user2 = create_user('otheruser', email='other@example.com')
        self.guild = create_guild('Los Guerreros', created_by=self.user)
        self.raid = create_raid(self.guild, self.user, name='Asalto Épico')

    def test_raid_list_get(self):
        """Raid list returns 200 for all users."""
        response = self.client.get(reverse('raid-list'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'wowapp/raid/list.html')

    def test_raid_detail_get(self):
        """Raid detail returns 200 for all users."""
        response = self.client.get(reverse('raid-detail', kwargs={'pk': self.raid.pk}))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'wowapp/raid/detail.html')

    def test_raid_create_unauthenticated(self):
        """Unauthenticated user is redirected from raid create."""
        response = self.client.get(reverse('raid-create'))
        self.assertEqual(response.status_code, 302)
        self.assertIn('/login/', response.url)

    def test_raid_create_authenticated(self):
        """Authenticated user can access raid create view."""
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get(reverse('raid-create'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'wowapp/raid/form.html')

    def test_raid_update_unauthenticated(self):
        """Unauthenticated user is redirected from raid update."""
        response = self.client.get(reverse('raid-update', kwargs={'pk': self.raid.pk}))
        self.assertEqual(response.status_code, 302)

    def test_raid_update_authenticated_creator(self):
        """Creator can access raid update view."""
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get(reverse('raid-update', kwargs={'pk': self.raid.pk}))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'wowapp/raid/form.html')

    def test_raid_delete_unauthenticated(self):
        """Unauthenticated user is redirected from raid delete."""
        response = self.client.get(reverse('raid-delete', kwargs={'pk': self.raid.pk}))
        self.assertEqual(response.status_code, 302)

    def test_raid_delete_authenticated_creator(self):
        """Creator can access raid delete confirmation."""
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get(reverse('raid-delete', kwargs={'pk': self.raid.pk}))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'wowapp/raid/confirm_delete.html')

    def test_raid_update_by_non_creator_forbidden(self):
        """Non-creator is forbidden from editing the raid."""
        self.client.login(username='otheruser', password='testpass123')
        response = self.client.get(reverse('raid-update', kwargs={'pk': self.raid.pk}))
        self.assertEqual(response.status_code, 403)


class StatsViewTests(TestCase):

    def test_stats_get(self):
        """Stats page returns 200 for all users."""
        response = self.client.get(reverse('stats'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'wowapp/stats.html')

    def test_stats_get_authenticated(self):
        """Stats page returns 200 for authenticated users."""
        user = create_user()
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get(reverse('stats'))
        self.assertEqual(response.status_code, 200)


class RegisterViewTests(TestCase):

    def test_register_get(self):
        """Register page returns 200 for unauthenticated users."""
        response = self.client.get(reverse('register'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'wowapp/register.html')

    def test_register_post_valid(self):
        """Valid registration creates a user and redirects to home."""
        data = {
            'username': 'newuser',
            'email': 'newuser@example.com',
            'password1': 'SuperSecurePass123!',
            'password2': 'SuperSecurePass123!',
        }
        response = self.client.post(reverse('register'), data)
        self.assertEqual(response.status_code, 302)
        self.assertTrue(User.objects.filter(username='newuser').exists())

    def test_register_post_invalid_duplicate_email(self):
        """Registration with duplicate email is invalid."""
        User.objects.create_user('existing', email='dup@example.com', password='pass123')
        data = {
            'username': 'newuser2',
            'email': 'dup@example.com',
            'password1': 'SuperSecurePass123!',
            'password2': 'SuperSecurePass123!',
        }
        response = self.client.post(reverse('register'), data)
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username='newuser2').exists())
