"""Board page layout (issue 109): the graph spreads for side lanes and row text is never cut off."""
from pathlib import Path

page = (Path(__file__).resolve().parents[2] / "bin" / "pr-chain-board").read_text(encoding="utf-8")


def has(text, why):
    assert text in page, why


has("dist*laneZoom()*th", "the horizontal spread must use the lane zoom")
has("dist*laneZoom());cam.lookAt", "the camera must use the same lane zoom as the spread")
has("measureText(txt)", "lane labels must be sized to their text")
has("calc(150px + var(--lanes,0)*34px)", "the graph needs room for each side lane")
has(".lr .t{color:var(--mid);overflow-wrap:anywhere}", "row titles must wrap")
for rule in (".lr .t{", ".lr .s{", ".why{"):
    body = page.split(rule, 1)[1].split("}", 1)[0]
    assert "ellipsis" not in body and "line-clamp" not in body, f"{rule} must show all of its text"
has("@media(max-width:700px){.lst{max-height:none}}", "phone lists must show whole rows")
repo_js = (Path(__file__).resolve().parents[1] / "board" / "repo.js").read_text(encoding="utf-8")
assert ".top .brand{flex-wrap:wrap" in repo_js, "the board tabs must wrap instead of being cut off"
assert "bar.className = 'bar'" in repo_js, "phone titles hide the separator bars"
print("ok  board layout (issue 109)")
