import pathlib
import contextlib

from starlette.applications import Starlette
from starlette.middleware import Middleware
from starlette.routing import Route, Mount
from starlette.staticfiles import StaticFiles

from . import db as dbmod
from . import seed_places
from . import storage
from . import home_data
from . import i18n
from . import content_en
from . import transit_data
from . import products_data
from . import attractions_data
from . import events_data
from .templating import templates
from .auth_router import get_current_user, routes as auth_routes
from .journal_router import routes as journal_routes
from .places_router import routes as places_routes
from .inquiry_router import routes as inquiry_routes
from .transit_router import routes as transit_routes
from .products_router import routes as products_routes
from .attractions_router import routes as attractions_routes
from .guide_router import routes as guide_routes
from .motion_router import routes as motion_routes
from .admin_attractions_router import routes as admin_attractions_routes
from .admin_events_router import routes as admin_events_routes
from .admin_router import routes as admin_routes
from .admin_products_router import routes as admin_products_routes

STATIC_DIR = pathlib.Path(__file__).resolve().parent / "static"


async def home(request):
    user = get_current_user(request)
    lang = i18n.lang_of(request)
    try:
        events, banner = events_data.view(lang)
    except Exception as exc:  # the home page should still show without the events table
        print(f"[home] events failed: {exc!r}", flush=True)
        events, banner = [], {"events": []}
    return templates.TemplateResponse(request, "home.html", {"active": "home", "user": user, "stats": home_data.stats(lang),
                                                             "banner": banner, "event_count": len(events)})


@contextlib.asynccontextmanager
async def lifespan(app):
    # Shows up in the Render logs, so a missing DATABASE_URL / CLOUDINARY_URL is easy to spot
    print("[storage] DB:", "PostgreSQL (DATABASE_URL)" if dbmod.DATABASE_URL else "SQLite (local disk, not persistent on Render)", flush=True)
    print("[storage] Photos:", "Cloudinary (CLOUDINARY_URL)" if storage.CLOUDINARY_URL else "local disk (not persistent on Render)", flush=True)
    dbmod.init_db()
    seed_places.seed()
    products_data.seed()
    products_data.seed_photos()
    products_data.seed_shipping()
    products_data.seed_shipping_details()
    attractions_data.seed()
    attractions_data.add_new_places()
    attractions_data.fill_photos()
    attractions_data.fill_extras()
    events_data.seed()
    events_data.fill_photos()
    content_en.seed_english()
    try:
        transit_data.sync_from_file()
    except Exception as exc:  # the rest of the site should still start
        print(f"[transit] import failed: {exc!r}", flush=True)
    yield


routes = [
    Route("/", home),
    *i18n.routes,
    *auth_routes,
    *journal_routes,
    *places_routes,
    *inquiry_routes,
    *transit_routes,
    *products_routes,
    *attractions_routes,
    *guide_routes,
    *motion_routes,
    *admin_routes,
    *admin_products_routes,
    *admin_attractions_routes,
    *admin_events_routes,
    Mount("/static", app=StaticFiles(directory=str(STATIC_DIR)), name="static"),
]

app = Starlette(debug=False, routes=routes, lifespan=lifespan, middleware=[Middleware(i18n.LangMiddleware)])
