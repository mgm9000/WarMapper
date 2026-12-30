"""What only the Greene chapter is asked (tests/pages/tables/chapters/greene-southern-campaign.csv holds the rest)."""
import os
import common as C


def files(rep, table):
    """the scorecard's own markup and rules in the player (D-387..D-396): a table inside .chscw, which a narrow pane stacks"""
    js, css = (open(os.path.join(C.ROOT, 'app', f), encoding='utf-8').read() for f in ('player.js', 'core.css'))
    rep.ok('<div class="chscw"><table class="chsc">' in js, 'player: the scorecard is not inside the .chscw wrapper'); rep.ok('@container chsc' in css and '.chscw{container' in css.replace(' ', ''), 'core.css: the scorecard rules (container and stacking) are missing')
