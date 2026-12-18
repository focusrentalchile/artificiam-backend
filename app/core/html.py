import html
import re

import nh3

ALLOWED_TAGS = {
    "p", "br", "h1", "h2", "h3", "h4", "strong", "b", "em", "i", "u", "s",
    "a", "ul", "ol", "li", "blockquote", "pre", "code", "span", "sub", "sup",
    "table", "thead", "tbody", "tfoot", "tr", "th", "td", "caption", "colgroup", "col",
}  # fmt: skip
ALLOWED_ATTRIBUTES = {
    "*": {"style"},
    "a": {"href", "title", "target"},
    "th": {"colspan", "rowspan", "scope"},
    "td": {"colspan", "rowspan"},
    "col": {"span"},
}
ALLOWED_STYLE_PROPERTIES = {"color", "background-color", "font-size", "text-align"}
ALLOWED_URL_SCHEMES = {"http", "https", "mailto", "tel"}

_BLOCK_BOUNDARY = re.compile(r"<(?:br\s*/?|/p|/h[1-6]|/li|/blockquote|/pre)>", re.IGNORECASE)
_WHITESPACE = re.compile(r"\s+")


def sanitize_html(value: str) -> str:
    """Keeps the rich-text formatting produced by the admin editor and drops anything executable."""
    return nh3.clean(
        value,
        tags=ALLOWED_TAGS,
        attributes=ALLOWED_ATTRIBUTES,
        filter_style_properties=ALLOWED_STYLE_PROPERTIES,
        url_schemes=ALLOWED_URL_SCHEMES,
        link_rel="noopener noreferrer nofollow",
    ).strip()


def html_to_text(value: str) -> str:
    spaced = _BLOCK_BOUNDARY.sub(" ", value)
    return _WHITESPACE.sub(" ", html.unescape(nh3.clean(spaced, tags=set()))).strip()


def summarize_html(value: str, max_length: int = 180) -> str:
    text = html_to_text(value)
    if len(text) <= max_length:
        return text
    return text[:max_length].rsplit(" ", 1)[0].rstrip(".,;:") + "…"
