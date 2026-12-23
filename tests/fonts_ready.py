"""Every page a check opens waits for its fonts before the first measurement (22 Dec 2026, the fonts came into the repo).

Importing this module is all a check does: Playwright's goto and reload then also wait until every font the page declares
(app/vendor/fonts/fonts.css) has arrived and document.fonts.ready has resolved. A browser fetches a font only when some text first
needs it, so document.fonts.ready alone can resolve before a face is there; that is why each declared face is asked for here.
A face that cannot be loaded does not stop the check here: tests/pages/standard.py is what fails on it.
"""
from playwright.sync_api import Page

WAIT = ("() => !document.fonts ? true : Promise.allSettled(Array.from(document.fonts, f => f.load()))"
        ".then(() => document.fonts.ready).then(() => true)")


def _waiting(name):
    plain = getattr(Page, name)

    def go(self, *a, **k):
        response = plain(self, *a, **k)
        self.evaluate(WAIT)
        return response
    setattr(Page, name, go)


for _name in ('goto', 'reload'):
    _waiting(_name)
