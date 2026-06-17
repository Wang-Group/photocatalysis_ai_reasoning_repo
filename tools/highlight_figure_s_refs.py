from copy import deepcopy
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile
import re

from lxml import etree


ROOT = Path(__file__).resolve().parents[1]
INPUT_DOCX = ROOT / "manuscript_v21.docx"
OUTPUT_DOCX = ROOT / "manuscript_v21_highlighted_FigureS.docx"

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
XML = "http://www.w3.org/XML/1998/namespace"
NS = {"w": W}
FIG_S_RE = re.compile(r"Figure\s+S\d+")


def qn(tag: str) -> str:
    return f"{{{W}}}{tag}"


def make_run(text: str, source_run, highlight: bool = False):
    run = etree.Element(qn("r"), nsmap=source_run.nsmap)
    run.attrib.update(source_run.attrib)

    rpr = source_run.find("w:rPr", namespaces=NS)
    if rpr is not None:
        rpr = deepcopy(rpr)
    else:
        rpr = etree.Element(qn("rPr"))

    if highlight:
        for old in rpr.findall("w:highlight", namespaces=NS):
            rpr.remove(old)
        hl = etree.SubElement(rpr, qn("highlight"))
        hl.set(qn("val"), "yellow")

    run.append(rpr)
    t = etree.SubElement(run, qn("t"))
    if text[:1].isspace() or text[-1:].isspace():
        t.set(f"{{{XML}}}space", "preserve")
    t.text = text
    return run


def split_highlight_run(run, text_el):
    text = text_el.text or ""
    matches = list(FIG_S_RE.finditer(text))
    if not matches:
        return 0

    parent = run.getparent()
    insert_idx = parent.index(run)
    pieces = []
    pos = 0
    for match in matches:
        if match.start() > pos:
            pieces.append((text[pos : match.start()], False))
        pieces.append((match.group(0), True))
        pos = match.end()
    if pos < len(text):
        pieces.append((text[pos:], False))

    parent.remove(run)
    for offset, (piece, is_highlight) in enumerate(pieces):
        if piece:
            parent.insert(insert_idx + offset, make_run(piece, run, is_highlight))
    return len(matches)


def paragraph_text(para):
    return "".join(t.text or "" for t in para.xpath(".//w:t", namespaces=NS))


def main():
    with ZipFile(INPUT_DOCX, "r") as zin:
        document_xml = zin.read("word/document.xml")

    parser = etree.XMLParser(remove_blank_text=False, recover=False)
    root = etree.fromstring(document_xml, parser)

    citations = []
    total = 0
    paragraphs = root.xpath(".//w:body//w:p", namespaces=NS)
    for para_idx, para in enumerate(paragraphs):
        para_before = paragraph_text(para)
        para_matches = FIG_S_RE.findall(para_before)
        if not para_matches:
            continue
        citations.extend((para_idx, m) for m in para_matches)

        # Copy the run list because we may replace runs in-place.
        for run in list(para.xpath(".//w:r[w:t]", namespaces=NS)):
            text_nodes = run.xpath("./w:t", namespaces=NS)
            if len(text_nodes) != 1:
                continue
            total += split_highlight_run(run, text_nodes[0])

    new_xml = etree.tostring(
        root,
        xml_declaration=True,
        encoding="UTF-8",
        standalone=True,
    )

    with ZipFile(INPUT_DOCX, "r") as zin, ZipFile(OUTPUT_DOCX, "w", ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if item.filename == "word/document.xml":
                data = new_xml
            zout.writestr(item, data)

    print(f"Wrote: {OUTPUT_DOCX}")
    print(f"Highlighted tokens: {total}")
    for para_idx, citation in citations:
        print(f"paragraph {para_idx}: {citation}")


if __name__ == "__main__":
    main()
