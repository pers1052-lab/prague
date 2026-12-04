from urllib.parse import quote

from starlette.routing import Route

from . import products_data
from .auth_router import get_current_user
from .templating import templates
from .i18n import lang_of, localize_rows


def maps_link(shop):
    """Google Maps search by name + address: exact directions even where our pin is approximate."""
    return "https://www.google.com/maps/search/?api=1&query=" + quote(f"{shop['name']}, {shop['address']}")


async def products_page(request):
    user = get_current_user(request)
    lang = lang_of(request)
    categories = localize_rows(products_data.catalog(), "product_category", ["name", "intro"], lang)
    for c in categories:
        localize_rows(c["products"], "product", ["name", "description", "tip"], lang)
        for p in c["products"]:
            localize_rows(p["shops"], "shop", ["name", "area", "note"], lang)
    for c in categories:
        for p in c["products"]:
            for s in p["shops"]:
                s["maps_url"] = maps_link(s)
    return templates.TemplateResponse(request, "products.html", {
        "active": "products", "user": user, "categories": categories,
    })


routes = [
    Route("/products", products_page, methods=["GET"]),
]
