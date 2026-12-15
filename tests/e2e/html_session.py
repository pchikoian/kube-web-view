"""Minimal stand-in for the unmaintained ``requests-html`` package.

requests-html pulls in pyppeteer, which pins ``urllib3<2`` and therefore
blocks security updates of urllib3. The e2e tests only need CSS selection,
element text/attrs and the list of links, which BeautifulSoup provides.
"""
from functools import cached_property

import requests
from bs4 import BeautifulSoup
from bs4 import Tag


class Element:
    def __init__(self, tag: Tag):
        self._tag = tag

    @property
    def text(self) -> str:
        return " ".join(self._tag.get_text().split())

    @property
    def attrs(self) -> dict:
        return {
            k: " ".join(v) if isinstance(v, list) else v
            for k, v in self._tag.attrs.items()
        }

    def find(self, selector: str, first: bool = False):
        if first:
            tag = self._tag.select_one(selector)
            return Element(tag) if tag is not None else None
        return [Element(t) for t in self._tag.select(selector)]


class HTML(Element):
    @property
    def links(self) -> set:
        links = set()
        for a in self._tag.select("a[href]"):
            href = a["href"].strip()
            if href and not href.startswith(("#", "javascript:", "mailto:")):
                links.add(href)
        return links


class HTMLResponse(requests.Response):
    @cached_property
    def html(self) -> HTML:
        return HTML(BeautifulSoup(self.content, "html.parser"))


class HTMLSession(requests.Session):
    def request(self, *args, **kwargs):
        response = super().request(*args, **kwargs)
        response.__class__ = HTMLResponse
        return response
