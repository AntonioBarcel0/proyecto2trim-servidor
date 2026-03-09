from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.utils import timezone
from .models import Guild, Character, Raid, RaidSignup


class UserRegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError('Este correo electrónico ya está registrado.')
        return email


class GuildForm(forms.ModelForm):
    class Meta:
        model = Guild
        fields = ['name', 'faction', 'realm_type', 'description', 'max_members', 'logo']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nombre de la hermandad'}),
            'faction': forms.Select(attrs={'class': 'form-control'}),
            'realm_type': forms.Select(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'max_members': forms.NumberInput(attrs={'class': 'form-control'}),
        }
        error_messages = {
            'name': {
                'required': 'El nombre de la hermandad es obligatorio.',
                'unique': 'Ya existe una hermandad con ese nombre.',
                'max_length': 'El nombre no puede superar los 100 caracteres.',
            },
            'faction': {
                'required': 'Debes seleccionar una facción.',
                'invalid_choice': 'Facción no válida. Elige entre Alianza o Horda.',
            },
            'max_members': {
                'required': 'El número máximo de miembros es obligatorio.',
                'invalid': 'Introduce un número entero válido.',
            },
        }

    def clean_name(self):
        name = self.cleaned_data.get('name')
        if name and len(name) < 3:
            raise forms.ValidationError('El nombre debe tener al menos 3 caracteres.')
        return name

    def clean_max_members(self):
        max_members = self.cleaned_data.get('max_members')
        if max_members is not None and (max_members < 1 or max_members > 1000):
            raise forms.ValidationError('El número de miembros debe estar entre 1 y 1000.')
        return max_members


class CharacterForm(forms.ModelForm):
    class Meta:
        model = Character
        fields = ['name', 'race', 'character_class', 'level', 'item_level', 'role', 'guild', 'biography']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'race': forms.Select(attrs={'class': 'form-control'}),
            'character_class': forms.Select(attrs={'class': 'form-control'}),
            'level': forms.NumberInput(attrs={'class': 'form-control'}),
            'item_level': forms.NumberInput(attrs={'class': 'form-control'}),
            'role': forms.Select(attrs={'class': 'form-control'}),
            'guild': forms.Select(attrs={'class': 'form-control'}),
            'biography': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
        }
        error_messages = {
            'name': {
                'required': 'El nombre del personaje es obligatorio.',
                'max_length': 'El nombre no puede superar los 50 caracteres.',
            },
            'race': {
                'required': 'Debes seleccionar una raza.',
                'invalid_choice': 'Raza no válida.',
            },
            'character_class': {
                'required': 'Debes seleccionar una clase.',
                'invalid_choice': 'Clase no válida.',
            },
            'level': {
                'required': 'El nivel es obligatorio.',
                'invalid': 'Introduce un número de nivel válido.',
            },
            'role': {
                'required': 'Debes seleccionar un rol.',
                'invalid_choice': 'Rol no válido.',
            },
        }

    def clean_level(self):
        level = self.cleaned_data.get('level')
        if level is not None and (level < 1 or level > 80):
            raise forms.ValidationError('El nivel debe estar entre 1 y 80.')
        return level

    def clean_item_level(self):
        item_level = self.cleaned_data.get('item_level')
        if item_level is not None and (item_level < 0 or item_level > 700):
            raise forms.ValidationError('El nivel de objeto debe estar entre 0 y 700.')
        return item_level

    def clean_name(self):
        name = self.cleaned_data.get('name')
        if name and len(name) < 2:
            raise forms.ValidationError('El nombre debe tener al menos 2 caracteres.')
        return name


class RaidForm(forms.ModelForm):
    class Meta:
        model = Raid
        fields = ['name', 'instance', 'difficulty', 'guild', 'scheduled_date', 'max_players', 'description']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'instance': forms.Select(attrs={'class': 'form-control'}),
            'difficulty': forms.Select(attrs={'class': 'form-control'}),
            'guild': forms.Select(attrs={'class': 'form-control'}),
            'scheduled_date': forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'}),
            'max_players': forms.NumberInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }
        error_messages = {
            'name': {
                'required': 'El nombre de la banda es obligatorio.',
                'max_length': 'El nombre no puede superar los 100 caracteres.',
            },
            'instance': {
                'required': 'Debes seleccionar una instancia.',
                'invalid_choice': 'Instancia no válida.',
            },
            'difficulty': {
                'required': 'Debes seleccionar una dificultad.',
                'invalid_choice': 'Dificultad no válida.',
            },
            'scheduled_date': {
                'required': 'La fecha de la banda es obligatoria.',
                'invalid': 'Introduce una fecha y hora válidas.',
            },
            'max_players': {
                'required': 'El número máximo de jugadores es obligatorio.',
                'invalid': 'Introduce un número válido.',
            },
        }

    def clean_scheduled_date(self):
        scheduled_date = self.cleaned_data.get('scheduled_date')
        if scheduled_date and scheduled_date < timezone.now():
            raise forms.ValidationError('La fecha debe ser en el futuro.')
        return scheduled_date

    def clean_max_players(self):
        max_players = self.cleaned_data.get('max_players')
        if max_players is not None and (max_players < 10 or max_players > 40):
            raise forms.ValidationError('El número de jugadores debe estar entre 10 y 40.')
        return max_players

    def clean(self):
        cleaned_data = super().clean()
        difficulty = cleaned_data.get('difficulty')
        max_players = cleaned_data.get('max_players')
        if difficulty == 'mythic' and max_players and max_players != 20:
            self.add_error('max_players', 'Las bandas míticas siempre tienen exactamente 20 jugadores.')
        return cleaned_data


class RaidSignupForm(forms.ModelForm):
    class Meta:
        model = RaidSignup
        fields = ['character', 'status', 'note']
        widgets = {
            'character': forms.Select(attrs={'class': 'form-control'}),
            'status': forms.Select(attrs={'class': 'form-control'}),
            'note': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nota opcional...'}),
        }
        error_messages = {
            'character': {
                'required': 'Debes seleccionar un personaje.',
                'invalid_choice': 'Personaje no válido.',
            },
            'status': {
                'required': 'Debes seleccionar un estado.',
                'invalid_choice': 'Estado no válido.',
            },
            'note': {
                'max_length': 'La nota no puede superar los 200 caracteres.',
            },
        }

    def __init__(self, *args, user=None, raid=None, **kwargs):
        super().__init__(*args, **kwargs)
        if user and raid:
            # Only show characters from the user that belong to the raid's guild
            self.fields['character'].queryset = Character.objects.filter(
                owner=user, guild=raid.guild
            )
        elif user:
            self.fields['character'].queryset = Character.objects.filter(owner=user)
