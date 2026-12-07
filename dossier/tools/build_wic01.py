"""Fill the WIC-01 registration form from a private team.json (kept out of git).

Usage: python3 build_wic01.py <template.docx> <team.json> <out.docx>
Signature date and signature stay blank for the team.
"""
import json
import re
import sys
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

sys.path.insert(0, str(Path(__file__).parent))
from content_wic02 import COVER, SUMMARY_WIC01  # noqa: E402

THEME = "Nông thôn thông minh và hòa nhập số"
RUN = '<w:r><w:rPr><w:noProof/><w:lang w:val="vi-VN"/></w:rPr><w:t xml:space="preserve">{}</w:t></w:r>'
CELL_RUN = '<w:r><w:rPr><w:noProof/><w:sz w:val="24"/><w:lang w:val="vi-VN"/></w:rPr><w:t xml:space="preserve">{}</w:t></w:r>'


def ptext(p: str) -> str:
    return "".join(re.findall(r"<w:t[^>]*>([^<]*)</w:t>", p))


def set_text(p: str, value: str) -> str:
    """Keep paragraph properties, replace all runs with one run."""
    m = re.match(r"(<w:p[ >].*?)(<w:r[ >].*)(</w:p>)$", p, flags=re.S)
    head = m.group(1) if m else p[:-len("</w:p>")]
    return head + RUN.format(escape(value)) + "</w:p>"


def fill(xml: str, team: dict) -> str:
    adv = team["advisor"]
    # one value per dotted block, in order; a block = consecutive all-dot paragraphs
    blocks = [team["team_name"], team["faculty"], team["school"], team["address"],
              adv["name"], adv["unit"], adv["contact"], COVER[2], COVER[5], SUMMARY_WIC01]
    paras = re.split(r"(?<=</w:p>)", xml)
    out, bi, prev_dot = [], 0, False
    for p in paras:
        t = ptext(p).strip()
        is_dot = bool(t) and re.fullmatch(r"[.\s]{10,}", t) is not None
        if is_dot:
            if not prev_dot:
                out.append(set_text(p, blocks[bi]))
                bi += 1
            # extra dotted lines of the same block are dropped
            prev_dot = True
            continue
        prev_dot = False
        if t == THEME:
            p = set_text(p, THEME + "  ☒ (đội chọn)").replace("<w:rPr><w:noProof/>", "<w:rPr><w:b/><w:noProof/>", 1)
        out.append(p)
    assert bi == len(blocks), f"filled {bi}/{len(blocks)} blocks"
    xml = "".join(out)
    school_short = "HCMUTE" if "HCMUTE" in team["school"] else team["school"]

    def row(m):
        tr = m.group(0)
        cells = re.findall(r"<w:tc>.*?</w:tc>", tr, flags=re.S)
        first = ptext(cells[0]).strip() if cells else ""
        if not first.isdigit() or int(first) > len(team["members"]):
            return tr
        mem = team["members"][int(first) - 1]
        for cell, v in zip(cells[1:], [mem["name"], mem["id"], school_short, mem["email"], mem["phone"]]):
            tr = tr.replace(cell, cell.replace("</w:p>", CELL_RUN.format(escape(v)) + "</w:p>", 1), 1)
        return tr

    return re.sub(r"<w:tr[ >].*?</w:tr>", row, xml, flags=re.S)


def main(template: Path, team_p: Path, out: Path) -> None:
    team = json.loads(team_p.read_text(encoding="utf-8"))
    zin = zipfile.ZipFile(template)
    out.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zout:
        for it in zin.infolist():
            data = zin.read(it.filename)
            if it.filename == "word/document.xml":
                data = fill(data.decode("utf-8"), team).encode("utf-8")
            zout.writestr(it, data)


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]))
