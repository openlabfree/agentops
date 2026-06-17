from app.utils.page_keys import PAGE_KEY_TO_ROUTE, ROUTE_TO_PAGE_KEY


def test_route_page_key_round_trip() -> None:
    for route, page_key in ROUTE_TO_PAGE_KEY.items():
        assert PAGE_KEY_TO_ROUTE[page_key] == route
