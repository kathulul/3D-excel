"""Write the viewer: one self-contained HTML file (data + libraries inlined; works offline and behind proxies)."""
import json
from pathlib import Path

HERE = Path(__file__).parent
TEMPLATE = HERE / "viewer.html"
LIBS = {"/*FORCE_GRAPH*/": "force-graph.min.js", "/*FORCE_GRAPH_3D*/": "3d-force-graph.min.js"}


def write_html(g: dict, path: Path) -> None:
    html = TEMPLATE.read_text(encoding="utf-8")
    for marker, name in LIBS.items():  # libraries first, so page titles can never collide with a marker
        html = html.replace(marker, (HERE / "vendor" / name).read_text(encoding="utf-8"), 1)
    # any "<" could open </script> or <!-- inside the script block; U+2028/9 break JS literals in older engines
    data = json.dumps({"nodes": g["nodes"], "links": g["links"]}, ensure_ascii=False)
    data = data.replace("<", "\\u003c").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")
    path.write_text(html.replace("/*DATA*/", data, 1), encoding="utf-8")
