"""Append affiliate tracking parameters to marketplace product deep_links."""
from urllib.parse import urlencode, urlparse, parse_qs, urlunparse

from shared.config.settings import settings

_MARKETPLACE_TAGS = {
    "wildberries": lambda: settings.AFFILIATE_WB_TAG,
    "ozon": lambda: settings.AFFILIATE_OZON_TAG,
    "lamoda": lambda: settings.AFFILIATE_LAMODA_TAG,
}


def append_affiliate(deep_link: str | None, marketplace: str | None) -> str | None:
    if not deep_link:
        return deep_link

    tag_getter = _MARKETPLACE_TAGS.get((marketplace or "").lower())
    if not tag_getter:
        return deep_link

    tag = tag_getter()
    if not tag:
        return deep_link

    parsed = urlparse(deep_link)
    params = parse_qs(parsed.query)
    params["utm_source"] = ["dresser"]
    params["utm_medium"] = ["app"]
    params["aff_id"] = [tag]
    new_query = urlencode(params, doseq=True)
    return urlunparse(parsed._replace(query=new_query))
