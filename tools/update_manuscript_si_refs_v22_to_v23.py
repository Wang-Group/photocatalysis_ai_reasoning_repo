from copy import deepcopy
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from lxml import etree


ROOT = Path(__file__).resolve().parents[1]
INPUT_DOCX = ROOT / "manuscript_v22.docx"
OUTPUT_DOCX = ROOT / "manuscript_v23_SI_refs_updated.docx"

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
NS = {"w": W}


def qn(tag: str) -> str:
    return f"{{{W}}}{tag}"


def run_text(run) -> str:
    return "".join(t.text or "" for t in run.xpath("./w:t", namespaces=NS))


def set_run_text(run, text: str):
    text_nodes = run.xpath("./w:t", namespaces=NS)
    if not text_nodes:
        t = etree.SubElement(run, qn("t"))
    else:
        t = text_nodes[0]
        for extra in text_nodes[1:]:
            extra.getparent().remove(extra)
    if text[:1].isspace() or text[-1:].isspace():
        t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    t.text = text


def ensure_highlight(run, color="yellow"):
    rpr = run.find("w:rPr", namespaces=NS)
    if rpr is None:
        rpr = etree.Element(qn("rPr"))
        run.insert(0, rpr)
    for old in rpr.findall("w:highlight", namespaces=NS):
        rpr.remove(old)
    hl = etree.SubElement(rpr, qn("highlight"))
    hl.set(qn("val"), color)


def clone_run_with_text(source_run, text: str, highlight: bool):
    run = deepcopy(source_run)
    set_run_text(run, text)
    if highlight:
        ensure_highlight(run)
    return run


def paragraph_text(para) -> str:
    return "".join(t.text or "" for t in para.xpath(".//w:t", namespaces=NS))


def replace_first_run_text(para, old: str, new: str, highlight=False):
    for run in para.xpath(".//w:r[w:t]", namespaces=NS):
        if run_text(run) == old:
            set_run_text(run, new)
            if highlight:
                ensure_highlight(run)
            return run
    raise RuntimeError(f"Could not find run text {old!r} in paragraph: {paragraph_text(para)[:200]}")


def replace_first_following_run_text(para, old: str, new: str):
    for run in para.xpath(".//w:r[w:t]", namespaces=NS):
        if run_text(run) == old:
            set_run_text(run, new)
            return run
    raise RuntimeError(f"Could not find following run text {old!r}")


def main():
    with ZipFile(INPUT_DOCX, "r") as zin:
        document_xml = zin.read("word/document.xml")

    parser = etree.XMLParser(remove_blank_text=False, recover=False)
    root = etree.fromstring(document_xml, parser)
    paragraphs = root.xpath(".//w:body//w:p", namespaces=NS)

    # Existing manuscript citations -> current SI_V9 citations.
    p43 = paragraphs[43]
    replace_first_run_text(p43, "Figure S56", "Figure S78", highlight=True)
    replace_first_following_run_text(p43, ", entry7 and 8)", ", entries 1 and 2)")

    p44 = paragraphs[44]
    replace_first_run_text(p44, "Figure S56", "Figure S87", highlight=True)
    replace_first_following_run_text(p44, ", entry5 and 6)", ", entries 5 and 6)")

    p49 = paragraphs[49]
    runs49 = p49.xpath(".//w:r", namespaces=NS)
    # Old ITX absorption citation was split as highlighted "Figure S" + "62".
    for idx, run in enumerate(runs49):
        if run_text(run) == "Figure S" and idx + 1 < len(runs49) and run_text(runs49[idx + 1]) == "62":
            set_run_text(run, "Figure S97")
            ensure_highlight(run)
            runs49[idx + 1].getparent().remove(runs49[idx + 1])
            break
    else:
        raise RuntimeError("Could not replace split Figure S62 citation")

    # Add explicit citation for the 422 nm Ni/THIQ absorption band.
    runs49 = p49.xpath(".//w:r", namespaces=NS)
    for idx, run in enumerate(runs49):
        if run_text(run) == "nm":
            parent = run.getparent()
            insert_at = parent.index(run) + 1
            parent.insert(insert_at, clone_run_with_text(run, " (", highlight=False))
            parent.insert(insert_at + 1, clone_run_with_text(run, "Figure S92", highlight=True))
            parent.insert(insert_at + 2, clone_run_with_text(run, ")", highlight=False))
            break
    else:
        raise RuntimeError("Could not find 422 nm insertion point")

    replace_first_run_text(p49, "Figure S61", "Figure S93", highlight=True)

    p55 = paragraphs[55]
    replace_first_run_text(p55, "Figure S58", "Figure S89", highlight=True)
    replace_first_following_run_text(p55, ", entry 8)", ", entries 1 and 8)")

    p56 = paragraphs[56]
    replace_first_run_text(p56, "Figure S57", "Figure S88", highlight=True)
    replace_first_following_run_text(p56, ", entry 4)", ", entries 1 and 4)")

    p62 = paragraphs[62]
    replace_first_run_text(p62, "Figure S59", "Figure S90", highlight=True)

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


if __name__ == "__main__":
    main()
