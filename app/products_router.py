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
        localize_rows(c["products"], "product", ["name", "description", "tip", "ship_method", "ship_cost", "ship_weight"], lang)
        for p in c["products"]:
            localize_rows(p["shops"], "shop", ["name", "area", "note"], lang)
    shop_sites = {}
    for c in categories:
        for p in c["products"]:
            p["ways"] = products_data.ways_of(p)
            for s in p["shops"]:
                s["maps_url"] = maps_link(s)
                if s.get("website"):
                    entry = shop_sites.setdefault(s["id"], {**s, "products": []})
                    entry["products"].append(p)
            p["shop_sites"] = [s for s in p["shops"] if s.get("website")]
    return templates.TemplateResponse(request, "products.html", {
        "active": "products", "user": user, "categories": categories,
        "ship_statuses": products_data.SHIP_STATUSES, "shipping_as_of": products_data.SHIPPING_AS_OF,
        "ship_rates": [(kg, kc, products_data.won(kc), ex) for kg, kc, ex in products_data.SHIP_RATES],
        "krw_per_czk": products_data.KRW_PER_CZK, "fx_period": products_data.FX_PERIOD,
        "ship_ways": products_data.SHIP_WAYS, "ship_sites": products_data.SHIP_SITES,
        "customs_site": products_data.CUSTOMS_SITE, "shop_sites": sorted(shop_sites.values(), key=lambda s: s["name"]),
    })


routes = [
    Route("/products", products_page, methods=["GET"]),
]
