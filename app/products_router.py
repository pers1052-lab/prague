from urllib.parse import quote

from starlette.routing import Route

from . import products_data
from .auth_router import get_current_user
from .templating import templates


def maps_link(shop):
    """Google Maps search by name + address: exact directions even where our pin is approximate."""
    return "https://www.google.com/maps/search/?api=1&query=" + quote(f"{shop['name']}, {shop['address']}")


async def products_page(request):
    user = get_current_user(request)
    categories = products_data.catalog()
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
