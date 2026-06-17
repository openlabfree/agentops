from __future__ import annotations

from typing import Literal

PageKey = Literal["home", "about", "gallery"]
PageRoute = Literal["/", "/about", "/gallery"]

ROUTE_TO_PAGE_KEY: dict[str, PageKey] = {
    "/": "home",
    "/about": "about",
    "/gallery": "gallery",
}

PAGE_KEY_TO_ROUTE: dict[PageKey, PageRoute] = {
    "home": "/",
    "about": "/about",
    "gallery": "/gallery",
}

VALID_PAGE_KEYS = frozenset(ROUTE_TO_PAGE_KEY.values())

FOOTER_BACKGROUND_MEDIA_URL_FRAGMENT = "footer"
