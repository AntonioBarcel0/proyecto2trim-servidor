# WoW Guild Manager

Aplicación web de gestión de hermandades y bandas de **World of Warcraft**, desarrollada con Django. Permite a los jugadores registrar sus personajes, crear hermandades, organizar bandas y ver estadísticas del servidor.

---

## Tabla de contenidos

- [Descripción](#descripción)
- [Tecnologías](#tecnologías)
- [Modelos](#modelos)
- [Funcionalidades](#funcionalidades)
- [Instalación](#instalación)
- [Uso](#uso)
- [Tests](#tests)
- [Estructura del proyecto](#estructura-del-proyecto)
- [Criterios de evaluación cumplidos](#criterios-de-evaluación-cumplidos)

---

## Descripción

WoW Guild Manager es una plataforma realista de gestión de contenido para World of Warcraft. Los usuarios pueden:

- Registrarse y gestionar sus personajes (raza, clase, nivel, rol...)
- Crear y unirse a hermandades de Alianza o Horda
- Organizar bandas (raids) con diferentes dificultades e instancias
- Inscribirse en bandas con sus personajes
- Consultar estadísticas del servidor con gráficos

La aplicación respeta la coherencia del lore: un personaje de Horda no puede unirse a una hermandad de Alianza, las bandas míticas tienen exactamente 20 jugadores, etc.

---

## Tecnologías

| Tecnología | Versión | Uso |
|---|---|---|
| Python | 3.11+ | Lenguaje base |
| Django | 4.2 | Framework web |
| django-filter | 23.0+ | Filtrado y ordenado de listas |
| Matplotlib | 3.7+ | Generación de gráficos de estadísticas |
| Pillow | 10.0+ | Gestión de imágenes (logos de hermandades) |
| Bootstrap | 5.3 (CDN) | Estilos y maquetación |
| SQLite | — | Base de datos (por defecto) |

---

## Modelos

### `Guild` — Hermandad
| Campo | Tipo | Descripción |
|---|---|---|
| `name` | CharField (único) | Nombre de la hermandad |
| `faction` | CharField (choices) | Alianza / Horda |
| `realm_type` | CharField (choices) | PvP / PvE / RP / RP-PvP |
| `description` | TextField | Descripción de la hermandad |
| `max_members` | IntegerField | Máximo de miembros (1-1000) |
| `logo` | ImageField | Logo opcional |
| `created_by` | ForeignKey(User) | Usuario creador |

**Validaciones:** nombre ≥ 3 caracteres, max_members entre 1 y 1000, descripción ≥ 10 caracteres si se rellena, facción válida.

---

### `Character` — Personaje
| Campo | Tipo | Descripción |
|---|---|---|
| `name` | CharField | Nombre del personaje |
| `race` | CharField (choices) | Raza (12 opciones) |
| `character_class` | CharField (choices) | Clase (10 opciones) |
| `level` | IntegerField | Nivel (1-80) |
| `item_level` | IntegerField | Nivel de objeto (0-700) |
| `role` | CharField (choices) | Tanque / Sanador / DPS |
| `guild` | ForeignKey(Guild) | Hermandad (opcional) |
| `owner` | ForeignKey(User) | Propietario |

**Validaciones:** nivel entre 1 y 80, item_level entre 0 y 700, nombre ≥ 2 caracteres, coherencia raza/facción con la hermandad.

---

### `Raid` — Banda
| Campo | Tipo | Descripción |
|---|---|---|
| `name` | CharField | Nombre de la banda |
| `instance` | CharField (choices) | Instancia (10 opciones) |
| `difficulty` | CharField (choices) | LFR / Normal / Heroico / Mítico |
| `guild` | ForeignKey(Guild) | Hermandad organizadora |
| `scheduled_date` | DateTimeField | Fecha programada (futura) |
| `max_players` | IntegerField | Jugadores máximos (10-40) |
| `created_by` | ForeignKey(User) | Usuario creador |

**Validaciones:** jugadores entre 10 y 40, fecha futura, nombre ≥ 3 caracteres, mítico = exactamente 20 jugadores.

---

### `RaidSignup` — Inscripción de Banda
| Campo | Tipo | Descripción |
|---|---|---|
| `raid` | ForeignKey(Raid) | Banda |
| `character` | ForeignKey(Character) | Personaje inscrito |
| `status` | CharField (choices) | Confirmado / Tentativo / Declinado |
| `note` | CharField | Nota opcional (≤ 200 chars) |

**Validaciones:** personaje debe pertenecer a la hermandad de la banda, no se puede superar el límite de confirmados, unicidad raid+personaje.

---

## Funcionalidades

### Autenticación
- Registro de usuario con validación de email único
- Login / Logout
- Restricción de acceso a vistas de creación, edición y borrado

### Hermandades
- Listar con filtrado por nombre y facción, ordenado, paginación (10/página)
- Ver detalle con miembros y próximas bandas
- Crear (requiere login)
- Editar / Eliminar (requiere ser el creador o staff)

### Personajes
- Listar con filtrado por nombre, raza, clase, rol y rango de nivel; paginación (12/página)
- Ver detalle con historial de inscripciones
- Crear (requiere login)
- Editar / Eliminar (requiere ser el propietario o staff)

### Bandas
- Listar con filtrado por nombre y dificultad, ordenado, paginación (10/página)
- Ver detalle con lista de inscritos y formulario de inscripción
- Crear (requiere login)
- Editar / Eliminar (requiere ser el creador o staff)
- Inscribirse con un personaje (requiere login)

### Estadísticas
Página con 6 gráficos generados con Matplotlib:
1. Personajes por clase (barras)
2. Personajes por raza (tarta)
3. Hermandades por facción (barras)
4. Nivel medio por clase (barras horizontales)
5. Bandas por dificultad (barras)
6. Distribución de roles (tarta)

---

## Instalación

### Requisitos previos
- Python 3.11 o superior
- pip

### Pasos

**1. Clona el repositorio**
```bash
git clone https://github.com/TU_USUARIO/TU_REPO.git
cd TU_REPO
```

**2. Crea y activa un entorno virtual**
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux / macOS
python3 -m venv venv
source venv/bin/activate
```

**3. Instala las dependencias**
```bash
pip install -r requirements.txt
```

**4. Aplica las migraciones**
```bash
python manage.py migrate
```

**5. Crea un superusuario (opcional, para el panel de administración)**
```bash
python manage.py createsuperuser
```

**6. Inicia el servidor**
```bash
python manage.py runserver
```

Abre el navegador en `http://127.0.0.1:8000`

---

## Uso

### Flujo básico recomendado

1. **Regístrate** en `/register/`
2. **Crea una hermandad** en `/guilds/create/` — elige facción (Alianza o Horda)
3. **Crea un personaje** en `/characters/create/` — asígnalo a tu hermandad (respeta la facción)
4. **Crea una banda** en `/raids/create/` — selecciona instancia, dificultad y fecha futura
5. **Inscribe tu personaje** en la banda desde el detalle de la banda (`/raids/<id>/`)
6. **Consulta estadísticas** en `/stats/`
7. **Panel de administración** en `/admin/` (solo superusuario)

### URLs principales

| URL | Descripción | Acceso |
|---|---|---|
| `/` | Página de inicio | Público |
| `/register/` | Registro de usuario | Público |
| `/login/` | Inicio de sesión | Público |
| `/logout/` | Cerrar sesión | Autenticado |
| `/guilds/` | Lista de hermandades | Público |
| `/guilds/create/` | Crear hermandad | Login requerido |
| `/guilds/<id>/edit/` | Editar hermandad | Creador / Staff |
| `/characters/` | Lista de personajes | Público |
| `/characters/create/` | Crear personaje | Login requerido |
| `/raids/` | Lista de bandas | Público |
| `/raids/create/` | Crear banda | Login requerido |
| `/raids/<id>/signup/` | Inscribirse en banda | Login requerido |
| `/stats/` | Estadísticas y gráficos | Público |
| `/admin/` | Panel de administración | Superusuario |

---

## Tests

El proyecto incluye **94 tests** organizados en 14 clases:

```bash
python manage.py test wowapp
```

| Grupo | Clases | Tests |
|---|---|---|
| Modelos | `GuildTests`, `CharacterTests`, `RaidTests`, `RaidSignupTests` | 25+ |
| Formularios | `GuildFormTests`, `CharacterFormTests`, `RaidFormTests`, `RaidSignupFormTests` | 24+ |
| Vistas | `HomeViewTests`, `GuildViewTests`, `CharacterViewTests`, `RaidViewTests`, `StatsViewTests`, `RegisterViewTests` | 45+ |

Cada vista se testea con usuario **sin autenticar** y con usuario **autenticado** con el rol/permiso adecuado.

---

## Estructura del proyecto

```
proyecto2/
├── manage.py
├── requirements.txt
├── setup.sh                    # Script de instalación (Linux/macOS)
├── setup.bat                   # Script de instalación (Windows)
├── .gitignore
├── README.md
├── proyecto2/                  # Configuración del proyecto Django
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
└── wowapp/                     # Aplicación principal
    ├── models.py               # Guild, Character, Raid, RaidSignup
    ├── forms.py                # 5 formularios con validaciones
    ├── filters.py              # Filtros con django-filter
    ├── views.py                # Vistas CBV y FBV + estadísticas
    ├── urls.py                 # 21 rutas URL
    ├── admin.py                # Registro en el panel de administración
    ├── tests.py                # 94 tests
    ├── migrations/
    │   └── 0001_initial.py
    └── templates/
        └── wowapp/
            ├── base.html       # Plantilla base (tema oscuro WoW)
            ├── home.html
            ├── login.html
            ├── register.html
            ├── stats.html      # 6 gráficos de estadísticas
            ├── guild/
            │   ├── list.html
            │   ├── detail.html
            │   ├── form.html
            │   └── confirm_delete.html
            ├── character/
            │   ├── list.html
            │   ├── detail.html
            │   ├── form.html
            │   └── confirm_delete.html
            └── raid/
                ├── list.html
                ├── detail.html
                ├── form.html
                └── confirm_delete.html
```

---

## Criterios de evaluación cumplidos

### Requisitos generales
- [x] Proyecto con temática coherente (gestión de hermandades WoW)
- [x] 4 modelos sin contar User: `Guild`, `Character`, `Raid`, `RaidSignup`
- [x] 4+ validaciones por modelo (con `clean()` y validadores de formulario)
- [x] Formulario por cada modelo con 3+ mensajes de error personalizados
- [x] 21 vistas relacionadas con modelos
- [x] 2+ bucles `for` en plantillas
- [x] Registro, login y logout
- [x] 9 vistas con restricción de acceso (`LoginRequiredMixin`, `UserPassesTestMixin`)

### UD4 — Tests
- [x] 5+ tests por modelo
- [x] 5+ tests por formulario
- [x] 2+ tests por vista (usuario sin autenticar + usuario autenticado)

### UD5 — Acceso a datos
- [x] Paginación en todas las listas (10-12 elementos por página)
- [x] Filtrado y ordenado en las 3 listas (`django-filter`)
- [x] Página de estadísticas con 6 gráficos (Matplotlib)

---

*Proyecto desarrollado para el módulo de Desarrollo de Aplicaciones Web.*
