from copy import deepcopy
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from lxml import etree


ROOT = Path(__file__).resolve().parents[2]
INPUT_DOCX = ROOT / "manuscript_v20.docx"
OUTPUT_DOCX = ROOT / "manuscript_v21.docx"

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
NS = {"w": W}


def qn(tag: str) -> str:
    return f"{{{W}}}{tag}"


def visible_text(el) -> str:
    parts = []
    for t in el.xpath(".//w:t", namespaces=NS):
        parts.append(t.text or "")
    return "".join(parts)


def clone_rpr(run):
    rpr = run.find("w:rPr", namespaces=NS)
    return deepcopy(rpr) if rpr is not None else None


def make_run(text: str, rpr=None, superscript: bool = False):
    run = etree.Element(qn("r"))
    if rpr is not None:
        run.append(deepcopy(rpr))
    if superscript:
        rpr_el = run.find("w:rPr", namespaces=NS)
        if rpr_el is None:
            rpr_el = etree.SubElement(run, qn("rPr"))
            run.insert(0, rpr_el)
        vert = etree.SubElement(rpr_el, qn("vertAlign"))
        vert.set(qn("val"), "superscript")
    t = etree.SubElement(run, qn("t"))
    if text[:1].isspace() or text[-1:].isspace():
        t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    t.text = text
    return run


def main():
    with ZipFile(INPUT_DOCX, "r") as zin:
        document_xml = zin.read("word/document.xml")

    parser = etree.XMLParser(remove_blank_text=False, recover=False)
    root = etree.fromstring(document_xml, parser)

    caption_para = None
    for para in root.xpath(".//w:body/w:p", namespaces=NS):
        txt = visible_text(para)
        if txt.startswith("Figure 5. Substrate expansion via"):
            caption_para = para
            break

    if caption_para is None:
        raise RuntimeError("Could not find the Figure 5 caption paragraph in manuscript_v20.docx")

    children = list(caption_para)
    start_idx = None
    for idx, child in enumerate(children):
        if child.tag == qn("r") and ". Substrate expansion via" in visible_text(child):
            start_idx = idx
            break

    if start_idx is None:
        raise RuntimeError("Could not locate the editable caption text after the Figure field")

    title_rpr = clone_rpr(children[start_idx])
    body_rpr = None
    for child in children[start_idx + 1 :]:
        if child.tag == qn("r") and visible_text(child).strip() == "(A)":
            body_rpr = clone_rpr(child)
            break
    if body_rpr is None:
        body_rpr = title_rpr

    for child in children[start_idx:]:
        caption_para.remove(child)

    title = (
        ". Substrate expansion guided by reasoning-enabled language models using "
        "experimental and literature data."
    )
    body = (
        " (A) A chemist queried a large language model supplied with a dataset "
        "comprising eighteen C-N cross-coupling literature reports and experimental "
        "observations. The model prioritized lower Ni loading and soluble organic "
        "bases/additives as experimentally testable strategies to modulate Ni "
        "speciation and reductive initiation. (B) Optimized condition 2, developed "
        "through human-AI reasoning and experimental refinement, uses quinuclidine "
        "as the base and Ni(acac)2 as the nickel source and was validated across a "
        "substrate scope. (C) Optimized condition 3, developed through human-AI "
        "reasoning and experimental refinement, uses 1,4-diazabicyclo[2.2.2]octane "
        "(DABCO) as the base. Yields were determined by "
    )
    yield_tail = (
        "F NMR using hexafluorobenzene as the internal standard. "
    )
    notes = [
        (
            "a",
            "Irradiation under 32 W compact fluorescent light for 24 h with fan cooling. ",
        ),
        (
            "b",
            "5 equivalents of aniline, 20 mol% 2-isopropylthioxanthone, "
            "3 equivalents of quinuclidine, 5 mol% Ni(acac)2. ",
        ),
        ("c", "Triethylamine instead of quinuclidine. "),
        (
            "d",
            "9 equivalents of 4-methoxyaniline, 20 mol% 2-isopropylthioxanthone, "
            "1.5 equivalents of quinuclidine, 5 mol% NiBr2\u00b7glyme, 440-450 nm, "
            "30 \u00b0C. ",
        ),
        (
            "e",
            "9 equivalents of 2-pyrrolidone, 20 mol% 2-isopropylthioxanthone, "
            "1.5 equivalents of DABCO, 5 mol% Ni(acac)2, 420-430 nm, 50 \u00b0C.",
        ),
    ]

    caption_para.append(make_run(title, title_rpr))
    caption_para.append(make_run(body, body_rpr))
    caption_para.append(make_run("19", body_rpr, superscript=True))
    caption_para.append(make_run(yield_tail, body_rpr))
    for label, text in notes:
        caption_para.append(make_run(label, body_rpr, superscript=True))
        caption_para.append(make_run(text, body_rpr))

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

    print(f"Wrote {OUTPUT_DOCX}")


if __name__ == "__main__":
    main()
