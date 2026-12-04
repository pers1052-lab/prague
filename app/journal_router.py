from starlette.routing import Route

from . import journal_data as data
from .auth_router import get_current_user
from .templating import templates
from .i18n import lang_of, localize


async def journal(request):
    lang = lang_of(request)
    return templates.TemplateResponse(request, "journal.html", {
        "active": "journal",
        "user": get_current_user(request),
        "days": localize(data.DAYS, lang),
        "trip_end": localize(data.TRIP_END, lang),
        "album_tabs": localize(data.ALBUM_TABS, lang),
        "album": localize(data.ALBUM, lang),
        "gallery": localize(data.GALLERY, lang),
    })


routes = [
    Route("/journal", journal),
]
