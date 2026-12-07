"""Fill the official WIC-02 template with dossier content.

Keeps the template's header, headings, fonts, page size, margins and signature block;
replaces dotted placeholder lines and the italic guidance lines with content.
Usage: python3 build_wic02.py <template.docx> <out.docx> [figure.png] [--team dossier/private/team.json]
"""
from __future__ import annotations

import re
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

from content_wic02 import COVER, MEMBERS, SECTIONS, DATA_LINE, FIGURE_CAPTION

RPR = '<w:rPr>{b}{i}<w:noProof/>{sz}<w:lang w:val="vi-VN"/></w:rPr>'


def run(text: str, b=False, i=False, sz=None) -> str:
    rpr = RPR.format(b="<w:b/>" if b else "", i="<w:i/>" if i else "",
                     sz=f'<w:sz w:val="{sz}"/><w:szCs w:val="{sz}"/>' if sz else "")
    return f'<w:r>{rpr}<w:t xml:space="preserve">{escape(text)}</w:t></w:r>'


def rich(text: str, sz=None) -> str:
    """'**bold**' segments become bold runs."""
    out = []
    for k, seg in enumerate(re.split(r"\*\*", text)):
        if seg:
            out.append(run(seg, b=(k % 2 == 1), sz=sz))
    return "".join(out)


def para(text: str, *, bullet=False, jc="both", sz=None, after=None, before=None, indent=None) -> str:
    ind = '<w:ind w:left="284" w:hanging="284"/>' if bullet else (f'<w:ind w:left="{indent}"/>' if indent else "")
    sp_attr = (f' w:before="{before}"' if before is not None else "") + (f' w:after="{after}"' if after is not None else "")
    sp = f"<w:spacing{sp_attr}/>" if sp_attr else ""
    body = rich(("– " if bullet else "") + text, sz=sz)
    return (f'<w:p><w:pPr>{sp}{ind}<w:jc w:val="{jc}"/><w:rPr><w:noProof/><w:lang w:val="vi-VN"/></w:rPr></w:pPr>'
            f"{body}</w:p>")


def table(rows: list[list[str]], widths: list[int], header=True, sz=22, bold_first_col=False, align="center") -> str:
    total = sum(widths)
    grid = "".join(f'<w:gridCol w:w="{w}"/>' for w in widths)
    trs = []
    for r_i, row in enumerate(rows):
        tcs = []
        for c_i, cell in enumerate(row):
            txt = f"**{cell}**" if (header and r_i == 0) or (bold_first_col and c_i == 0) else cell
            tcs.append(f'<w:tc><w:tcPr><w:tcW w:w="{widths[c_i]}" w:type="dxa"/></w:tcPr>'
                       f'<w:p><w:pPr><w:spacing w:before="20" w:after="20"/><w:jc w:val="{"left" if c_i == 0 else align}"/></w:pPr>'
                       f"{rich(txt, sz=sz)}</w:p></w:tc>")
        trs.append("<w:tr>" + "".join(tcs) + "</w:tr>")
    border = '<w:{0} w:val="single" w:sz="4" w:space="0" w:color="auto"/>'
    borders = "".join(border.format(x) for x in ("top", "left", "bottom", "right", "insideH", "insideV"))
    return (f'<w:tbl><w:tblPr><w:tblW w:w="{total}" w:type="dxa"/><w:tblBorders>{borders}</w:tblBorders>'
            f'<w:tblLayout w:type="fixed"/><w:tblCellMar><w:top w:w="40" w:type="dxa"/><w:left w:w="100" w:type="dxa"/>'
            f'<w:bottom w:w="40" w:type="dxa"/><w:right w:w="100" w:type="dxa"/></w:tblCellMar></w:tblPr><w:tblGrid>{grid}</w:tblGrid>{"".join(trs)}</w:tbl>')


def image_para(rid: str, cx_emu: int, cy_emu: int) -> str:
    return (
        '<w:p><w:pPr><w:keepNext/><w:spacing w:before="120" w:after="0"/><w:jc w:val="center"/></w:pPr><w:r><w:drawing>'
        f'<wp:inline distT="0" distB="0" distL="0" distR="0"><wp:extent cx="{cx_emu}" cy="{cy_emu}"/>'
        '<wp:docPr id="101" name="fig1"/><wp:cNvGraphicFramePr><a:graphicFrameLocks noChangeAspect="1"/></wp:cNvGraphicFramePr>'
        '<a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
        '<pic:pic><pic:nvPicPr><pic:cNvPr id="101" name="fig1.png"/><pic:cNvPicPr/></pic:nvPicPr>'
        f'<pic:blipFill><a:blip r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
        f'<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx_emu}" cy="{cy_emu}"/></a:xfrm>'
        '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic></a:graphicData></a:graphic>'
        "</wp:inline></w:drawing></w:r></w:p>"
    )


def render_block(item) -> str:
    kind = item[0]
    if kind == "p":
        return para(item[1])
    if kind == "b":
        return para(item[1], bullet=True)
    if kind == "t":
        return table(item[1], item[2])
    if kind == "fig":
        return "__FIGURE__"
    raise ValueError(kind)


def apply_team(team: dict) -> tuple[list[str], list[list[str]]]:
    """Fill cover and member table from a private team.json (kept out of git)."""
    cover = list(COVER)
    cover[0] = team["team_name"]
    cover[1] = team["school"]
    cover[3] = [f'{m["name"]} ({m["role_short"]})' for m in team["members"]]
    cover[3].append(f'{team["advisor"]["name"]} (giảng viên hướng dẫn)')
    members = [[m["name"], m["role"]] for m in team["members"]]
    members.append([f'{team["advisor"]["name"]} (GVHD)', "Hướng dẫn học thuật"])
    return cover, members


def build(template: Path, out: Path, figure: Path | None, team: dict | None = None) -> None:
    cover_list, member_rows = apply_team(team) if team else (COVER, MEMBERS)
    tmp = Path(tempfile.mkdtemp())
    zipfile.ZipFile(template).extractall(tmp)
    doc_p = tmp / "word" / "document.xml"
    x = doc_p.read_text(encoding="utf-8")
    body_start = x.index("<w:body>") + len("<w:body>")
    sect = x.rindex("<w:sectPr")
    body = x[body_start:sect]
    blocks = re.findall(r"<w:p[ >].*?</w:p>|<w:tbl>.*?</w:tbl>", body, flags=re.S)

    def text(b):
        return "".join(re.findall(r"<w:t[^>]*>([^<]*)</w:t>", b))

    out_blocks = []
    cover_iter = iter(cover_list)
    i = 0
    section = None
    while i < len(blocks):
        b, t = blocks[i], text(blocks[i])
        head = re.match(r"^(\d)\. ", t)
        if head and "<w:b/>" in b:
            section = int(head.group(1))
            out_blocks.append(b)
            if section >= 2 and section in SECTIONS:
                out_blocks += [render_block(it) for it in SECTIONS[section]]
            i += 1
            continue
        if t.startswith("(") and t.endswith(")") and "<w:i/>" in b and section and section >= 2:
            i += 1  # drop template guidance line
            continue
        if section == 1 and i + 1 < len(blocks) and re.fullmatch(r"\.{10,}", text(blocks[i + 1]).strip()):
            value = next(cover_iter)
            label = f"**{t.rstrip(':').strip()}:**"
            if isinstance(value, list):  # one line per person
                out_blocks.append(para(label, jc="left", after=0))
                for k, line in enumerate(value):
                    out_blocks.append(para(f"{k + 1}. {line}", jc="left", indent=284,
                                           after=None if k == len(value) - 1 else 0))
            else:
                out_blocks.append(para(f"{label} {value}", jc="left"))
            i += 2
            continue
        if re.fullmatch(r"\.{10,}", t.strip()):
            i += 1  # section 2-9 dotted lines replaced by content above
            continue
        if t.startswith("Hồ sơ có thể sử dụng dữ liệu công khai"):
            out_blocks.append(para(DATA_LINE, before=120))
            i += 1
            continue
        if b.startswith("<w:tbl>"):
            out_blocks.append(table([["Thành viên", "Nhiệm vụ và đóng góp"]] + member_rows, [2835, 6237], align="left"))
            i += 1
            continue
        out_blocks.append(b)
        i += 1
    new_body = "".join(out_blocks)
    if figure is not None:
        media = tmp / "word" / "media"
        media.mkdir(exist_ok=True)
        shutil.copy(figure, media / "fig1.png")
        rels_p = tmp / "word" / "_rels" / "document.xml.rels"
        rels = rels_p.read_text(encoding="utf-8")
        rels = rels.replace("</Relationships>",
                            '<Relationship Id="rIdFig1" Type="http://schemas.openxmlformats.org/officeDocument/2006/'
                            'relationships/image" Target="media/fig1.png"/></Relationships>')
        rels_p.write_text(rels, encoding="utf-8")
        ct_p = tmp / "[Content_Types].xml"
        ct = ct_p.read_text(encoding="utf-8")
        if 'Extension="png"' not in ct:
            ct = ct.replace("<Default Extension=\"xml\"", '<Default Extension="png" ContentType="image/png"/><Default Extension="xml"')
        ct_p.write_text(ct, encoding="utf-8")
        import struct
        with open(figure, "rb") as fh:
            head = fh.read(24)
        px_w, px_h = struct.unpack(">II", head[16:24])  # PNG IHDR
        w_cm = 12.5
        h_cm = w_cm * px_h / px_w
        fig_xml = image_para("rIdFig1", int(w_cm * 360000), int(h_cm * 360000)) + para(FIGURE_CAPTION, jc="center", sz=20)
        new_body = new_body.replace("__FIGURE__", fig_xml)
    else:
        new_body = new_body.replace("__FIGURE__", "")
    ns = {"wp": "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing",
          "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
          "pic": "http://schemas.openxmlformats.org/drawingml/2006/picture",
          "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships"}
    root_open = re.search(r"<w:document[^>]*>", x).group(0)
    new_open = root_open
    for k, v in ns.items():
        if f"xmlns:{k}=" not in new_open:
            new_open = new_open[:-1] + f' xmlns:{k}="{v}">'
    x = x.replace(root_open, new_open, 1)
    body_start = x.index("<w:body>") + len("<w:body>")
    sect = x.rindex("<w:sectPr")
    x = x[:body_start] + new_body + x[sect:]
    doc_p.write_text(x, encoding="utf-8")
    out.parent.mkdir(parents=True, exist_ok=True)
    if out.exists():
        out.unlink()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(tmp.rglob("*")):
            if f.is_file():
                z.write(f, f.relative_to(tmp).as_posix())
    shutil.rmtree(tmp)


if __name__ == "__main__":
    import json
    args = sys.argv[1:]
    team = None
    if "--team" in args:
        k = args.index("--team")
        team = json.loads(Path(args[k + 1]).read_text(encoding="utf-8"))
        del args[k:k + 2]
    build(Path(args[0]), Path(args[1]), Path(args[2]) if len(args) > 2 else None, team)
