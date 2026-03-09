from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required, permission_required
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib import messages
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from django.db.models import Count, Avg, Max, Min
from django.core.paginator import Paginator
from django.http import HttpResponseForbidden
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import io
import base64
from .models import Guild, Character, Raid, RaidSignup
from .forms import UserRegisterForm, GuildForm, CharacterForm, RaidForm, RaidSignupForm
from .filters import CharacterFilter, GuildFilter, RaidFilter


def generate_chart(fig):
    buf = io.BytesIO()
    fig.savefig(buf, format='png', bbox_inches='tight')
    buf.seek(0)
    img_base64 = base64.b64encode(buf.read()).decode('utf-8')
    plt.close(fig)
    return img_base64


def home(request):
    total_guilds = Guild.objects.count()
    total_characters = Character.objects.count()
    total_raids = Raid.objects.count()
    recent_raids = Raid.objects.order_by('scheduled_date')[:5]
    context = {
        'total_guilds': total_guilds,
        'total_characters': total_characters,
        'total_raids': total_raids,
        'recent_raids': recent_raids,
    }
    return render(request, 'wowapp/home.html', context)


def register(request):
    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, '¡Cuenta creada con éxito! Bienvenido a Azeroth.')
            return redirect('home')
    else:
        form = UserRegisterForm()
    return render(request, 'wowapp/register.html', {'form': form})


# --- GUILD VIEWS ---

class GuildListView(ListView):
    model = Guild
    template_name = 'wowapp/guild/list.html'
    context_object_name = 'guilds'
    paginate_by = 10

    def get_queryset(self):
        queryset = Guild.objects.annotate(member_count=Count('members'))
        self.filter = GuildFilter(self.request.GET, queryset=queryset)
        return self.filter.qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['filter'] = self.filter
        return context


class GuildDetailView(DetailView):
    model = Guild
    template_name = 'wowapp/guild/detail.html'
    context_object_name = 'guild'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['members'] = self.object.members.all()[:10]
        context['upcoming_raids'] = self.object.raids.order_by('scheduled_date')[:5]
        return context


class GuildCreateView(LoginRequiredMixin, CreateView):
    model = Guild
    form_class = GuildForm
    template_name = 'wowapp/guild/form.html'
    success_url = reverse_lazy('guild-list')

    def form_valid(self, form):
        form.instance.created_by = self.request.user
        messages.success(self.request, 'Hermandad creada con éxito.')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Crear Hermandad'
        return context


class GuildUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Guild
    form_class = GuildForm
    template_name = 'wowapp/guild/form.html'
    success_url = reverse_lazy('guild-list')

    def test_func(self):
        guild = self.get_object()
        return self.request.user == guild.created_by or self.request.user.is_staff

    def form_valid(self, form):
        messages.success(self.request, 'Hermandad actualizada con éxito.')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Editar Hermandad'
        return context


class GuildDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = Guild
    template_name = 'wowapp/guild/confirm_delete.html'
    success_url = reverse_lazy('guild-list')

    def test_func(self):
        guild = self.get_object()
        return self.request.user == guild.created_by or self.request.user.is_staff

    def form_valid(self, form):
        messages.success(self.request, 'Hermandad eliminada.')
        return super().form_valid(form)


# --- CHARACTER VIEWS ---

class CharacterListView(ListView):
    model = Character
    template_name = 'wowapp/character/list.html'
    context_object_name = 'characters'
    paginate_by = 12

    def get_queryset(self):
        queryset = Character.objects.select_related('guild', 'owner')
        self.filter = CharacterFilter(self.request.GET, queryset=queryset)
        return self.filter.qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['filter'] = self.filter
        return context


class CharacterDetailView(DetailView):
    model = Character
    template_name = 'wowapp/character/detail.html'
    context_object_name = 'character'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['signups'] = self.object.raid_signups.select_related('raid').order_by('-signed_at')[:5]
        return context


class CharacterCreateView(LoginRequiredMixin, CreateView):
    model = Character
    form_class = CharacterForm
    template_name = 'wowapp/character/form.html'
    success_url = reverse_lazy('character-list')

    def form_valid(self, form):
        form.instance.owner = self.request.user
        messages.success(self.request, 'Personaje creado con éxito.')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Crear Personaje'
        return context


class CharacterUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Character
    form_class = CharacterForm
    template_name = 'wowapp/character/form.html'
    success_url = reverse_lazy('character-list')

    def test_func(self):
        character = self.get_object()
        return self.request.user == character.owner or self.request.user.is_staff

    def form_valid(self, form):
        messages.success(self.request, 'Personaje actualizado con éxito.')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Editar Personaje'
        return context


class CharacterDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = Character
    template_name = 'wowapp/character/confirm_delete.html'
    success_url = reverse_lazy('character-list')

    def test_func(self):
        character = self.get_object()
        return self.request.user == character.owner or self.request.user.is_staff

    def form_valid(self, form):
        messages.success(self.request, 'Personaje eliminado.')
        return super().form_valid(form)


# --- RAID VIEWS ---

class RaidListView(ListView):
    model = Raid
    template_name = 'wowapp/raid/list.html'
    context_object_name = 'raids'
    paginate_by = 10

    def get_queryset(self):
        queryset = Raid.objects.select_related('guild').annotate(signup_count=Count('signups'))
        self.filter = RaidFilter(self.request.GET, queryset=queryset)
        return self.filter.qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['filter'] = self.filter
        return context


class RaidDetailView(DetailView):
    model = Raid
    template_name = 'wowapp/raid/detail.html'
    context_object_name = 'raid'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['signups'] = self.object.signups.select_related('character').all()
        context['signup_form'] = RaidSignupForm(user=self.request.user if self.request.user.is_authenticated else None, raid=self.object)
        context['user_signup'] = None
        if self.request.user.is_authenticated:
            user_chars = self.request.user.characters.all()
            context['user_signup'] = RaidSignup.objects.filter(
                raid=self.object, character__in=user_chars
            ).first()
        return context


class RaidCreateView(LoginRequiredMixin, CreateView):
    model = Raid
    form_class = RaidForm
    template_name = 'wowapp/raid/form.html'
    success_url = reverse_lazy('raid-list')

    def form_valid(self, form):
        form.instance.created_by = self.request.user
        messages.success(self.request, 'Banda creada con éxito.')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Crear Banda'
        return context


class RaidUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Raid
    form_class = RaidForm
    template_name = 'wowapp/raid/form.html'
    success_url = reverse_lazy('raid-list')

    def test_func(self):
        raid = self.get_object()
        return self.request.user == raid.created_by or self.request.user.is_staff

    def form_valid(self, form):
        messages.success(self.request, 'Banda actualizada con éxito.')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Editar Banda'
        return context


class RaidDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = Raid
    template_name = 'wowapp/raid/confirm_delete.html'
    success_url = reverse_lazy('raid-list')

    def test_func(self):
        raid = self.get_object()
        return self.request.user == raid.created_by or self.request.user.is_staff

    def form_valid(self, form):
        messages.success(self.request, 'Banda eliminada.')
        return super().form_valid(form)


@login_required
def raid_signup(request, pk):
    raid = get_object_or_404(Raid, pk=pk)
    if request.method == 'POST':
        form = RaidSignupForm(request.POST, user=request.user, raid=raid)
        if form.is_valid():
            signup = form.save(commit=False)
            signup.raid = raid
            signup.save()
            messages.success(request, 'Inscripción realizada con éxito.')
            return redirect('raid-detail', pk=raid.pk)
        else:
            messages.error(request, 'Error en la inscripción.')
    return redirect('raid-detail', pk=raid.pk)


# --- STATS VIEW ---

def statistics(request):
    charts = {}

    # 1. Characters by class
    class_data = Character.objects.values('character_class').annotate(count=Count('id')).order_by('-count')
    if class_data:
        fig, ax = plt.subplots(figsize=(8, 5))
        classes = [d['character_class'] for d in class_data]
        counts = [d['count'] for d in class_data]
        ax.bar(classes, counts, color='#4a90d9')
        ax.set_title('Personajes por Clase', fontsize=14, fontweight='bold')
        ax.set_xlabel('Clase')
        ax.set_ylabel('Cantidad')
        plt.xticks(rotation=45, ha='right')
        charts['class_chart'] = generate_chart(fig)

    # 2. Characters by race
    race_data = Character.objects.values('race').annotate(count=Count('id')).order_by('-count')
    if race_data:
        fig, ax = plt.subplots(figsize=(8, 5))
        races = [d['race'] for d in race_data]
        counts = [d['count'] for d in race_data]
        colors = ['#e74c3c', '#3498db', '#2ecc71', '#f39c12', '#9b59b6', '#1abc9c',
                  '#e67e22', '#34495e', '#e91e63', '#00bcd4', '#ff5722', '#607d8b']
        ax.pie(counts, labels=races, autopct='%1.1f%%', colors=colors[:len(races)])
        ax.set_title('Personajes por Raza', fontsize=14, fontweight='bold')
        charts['race_chart'] = generate_chart(fig)

    # 3. Guilds by faction
    faction_data = Guild.objects.values('faction').annotate(count=Count('id'))
    if faction_data:
        fig, ax = plt.subplots(figsize=(6, 4))
        factions = [d['faction'] for d in faction_data]
        counts = [d['count'] for d in faction_data]
        faction_colors = ['#4a90d9' if f == 'alliance' else '#c0392b' for f in factions]
        ax.bar(factions, counts, color=faction_colors)
        ax.set_title('Hermandades por Facción', fontsize=14, fontweight='bold')
        ax.set_xlabel('Facción')
        ax.set_ylabel('Cantidad')
        charts['faction_chart'] = generate_chart(fig)

    # 4. Average level by class
    level_data = Character.objects.values('character_class').annotate(avg_level=Avg('level')).order_by('character_class')
    if level_data:
        fig, ax = plt.subplots(figsize=(8, 5))
        classes = [d['character_class'] for d in level_data]
        avg_levels = [round(d['avg_level'], 1) for d in level_data]
        bars = ax.barh(classes, avg_levels, color='#2ecc71')
        ax.set_title('Nivel Medio por Clase', fontsize=14, fontweight='bold')
        ax.set_xlabel('Nivel Medio')
        ax.set_xlim(0, 80)
        charts['level_chart'] = generate_chart(fig)

    # 5. Raids by difficulty
    difficulty_data = Raid.objects.values('difficulty').annotate(count=Count('id'))
    if difficulty_data:
        fig, ax = plt.subplots(figsize=(6, 4))
        difficulties = [d['difficulty'] for d in difficulty_data]
        counts = [d['count'] for d in difficulty_data]
        diff_colors = {'lfr': '#95a5a6', 'normal': '#3498db', 'heroic': '#9b59b6', 'mythic': '#e74c3c'}
        colors_list = [diff_colors.get(d, '#bdc3c7') for d in difficulties]
        ax.bar(difficulties, counts, color=colors_list)
        ax.set_title('Bandas por Dificultad', fontsize=14, fontweight='bold')
        ax.set_xlabel('Dificultad')
        ax.set_ylabel('Cantidad')
        charts['difficulty_chart'] = generate_chart(fig)

    # 6. Characters by role
    role_data = Character.objects.values('role').annotate(count=Count('id'))
    if role_data:
        fig, ax = plt.subplots(figsize=(6, 4))
        roles = [d['role'] for d in role_data]
        counts = [d['count'] for d in role_data]
        role_colors = {'tank': '#3498db', 'healer': '#2ecc71', 'dps': '#e74c3c'}
        colors_list = [role_colors.get(r, '#bdc3c7') for r in roles]
        ax.pie(counts, labels=roles, autopct='%1.1f%%', colors=colors_list)
        ax.set_title('Distribución de Roles', fontsize=14, fontweight='bold')
        charts['role_chart'] = generate_chart(fig)

    stats = {
        'total_guilds': Guild.objects.count(),
        'total_characters': Character.objects.count(),
        'total_raids': Raid.objects.count(),
        'total_signups': RaidSignup.objects.count(),
        'avg_character_level': Character.objects.aggregate(avg=Avg('level'))['avg'] or 0,
        'max_item_level': Character.objects.aggregate(max=Max('item_level'))['max'] or 0,
    }

    return render(request, 'wowapp/stats.html', {'charts': charts, 'stats': stats})
