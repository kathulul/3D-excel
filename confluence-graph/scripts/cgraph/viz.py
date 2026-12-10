"""Write the self-contained viewer: graph data embedded in one HTML file."""
import json
from pathlib import Path

TEMPLATE = Path(__file__).with_name("viewer.html")


def write_html(g: dict, path: Path) -> None:
    # "</" would end the <script> block early; U+2028/9 break JS string literals in older engines
    data = json.dumps({"nodes": g["nodes"], "links": g["links"]}, ensure_ascii=False)
    data = data.replace("</", "<\\/").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")
    path.write_text(TEMPLATE.read_text(encoding="utf-8").replace("/*DATA*/", data, 1), encoding="utf-8")
