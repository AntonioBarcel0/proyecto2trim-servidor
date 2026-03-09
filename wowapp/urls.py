from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register, name='register'),
    path('login/', auth_views.LoginView.as_view(template_name='wowapp/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='home'), name='logout'),
    path('stats/', views.statistics, name='stats'),

    # Guilds
    path('guilds/', views.GuildListView.as_view(), name='guild-list'),
    path('guilds/<int:pk>/', views.GuildDetailView.as_view(), name='guild-detail'),
    path('guilds/create/', views.GuildCreateView.as_view(), name='guild-create'),
    path('guilds/<int:pk>/edit/', views.GuildUpdateView.as_view(), name='guild-update'),
    path('guilds/<int:pk>/delete/', views.GuildDeleteView.as_view(), name='guild-delete'),

    # Characters
    path('characters/', views.CharacterListView.as_view(), name='character-list'),
    path('characters/<int:pk>/', views.CharacterDetailView.as_view(), name='character-detail'),
    path('characters/create/', views.CharacterCreateView.as_view(), name='character-create'),
    path('characters/<int:pk>/edit/', views.CharacterUpdateView.as_view(), name='character-update'),
    path('characters/<int:pk>/delete/', views.CharacterDeleteView.as_view(), name='character-delete'),

    # Raids
    path('raids/', views.RaidListView.as_view(), name='raid-list'),
    path('raids/<int:pk>/', views.RaidDetailView.as_view(), name='raid-detail'),
    path('raids/create/', views.RaidCreateView.as_view(), name='raid-create'),
    path('raids/<int:pk>/edit/', views.RaidUpdateView.as_view(), name='raid-update'),
    path('raids/<int:pk>/delete/', views.RaidDeleteView.as_view(), name='raid-delete'),
    path('raids/<int:pk>/signup/', views.raid_signup, name='raid-signup'),
]
