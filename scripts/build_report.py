# -*- coding: utf-8 -*-
"""Assemble FitCore Gym Word report and run automated OOXML citation/media audit."""
import re
import sys
import zipfile
from pathlib import Path
from lxml import etree

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))

from docx_helpers import init_document
from content_front_and_ch1 import build_front_matter_and_ch1
from content_ch2_part1 import build_ch2_part1
from content_ch2_part2 import build_ch2_part2
from references_data import REFERENCES

ROOT = SCRIPT_DIR.parent
OUT_DOCX = ROOT / "2452010016_DoPhuPhi_PTTK_HTTT_QuanLyPhongGym.docx"

W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
R_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
REL_NS = "http://schemas.openxmlformats.org/package/2006/relationships"


def audit_docx(path: Path):
    print("\n=== OOXML AUDIT ===")
    with zipfile.ZipFile(path, "r") as z:
        media = sorted([n for n in z.namelist() if n.startswith("word/media/") and not n.endswith("/")])
        print(f"Embedded media files: {len(media)} (expected 30 = 1 logo + 17 diagrams + 12 UI mockups)")
        assert len(media) == 30, f"Expected 30 embedded images, found {len(media)}"

        doc_xml = etree.fromstring(z.read("word/document.xml"))
        rels_xml = etree.fromstring(z.read("word/_rels/document.xml.rels"))

        # Check bookmarks Ref_1..Ref_15
        bms = set(doc_xml.xpath("//w:bookmarkStart/@w:name", namespaces={"w": W_NS}))
        expected_bms = {f"Ref_{r['id']}" for r in REFERENCES}
        missing_bms = sorted(expected_bms - bms)
        print(f"Ref bookmarks found: {len(expected_bms & bms)}/{len(expected_bms)} | missing={missing_bms}")
        assert not missing_bms, f"Missing bookmarks: {missing_bms}"

        # Check internal anchor hyperlinks
        anchors = doc_xml.xpath("//w:hyperlink/@w:anchor", namespaces={"w": W_NS})
        cited_refs = {a for a in anchors if a.startswith("Ref_")}
        orphan_refs = sorted(expected_bms - cited_refs)
        print(f"Internal citation hyperlinks: {len([a for a in anchors if a.startswith('Ref_')])} total, {len(cited_refs)}/{len(expected_bms)} unique | orphans={orphan_refs}")
        assert not orphan_refs, f"Orphan references never cited: {orphan_refs}"

        # Check raw unlinked [k] in body before TÀI LIỆU THAM KHẢO
        raw_hits = []
        in_refs = False
        for p in doc_xml.xpath("//w:body/w:p", namespaces={"w": W_NS}):
            full_txt = "".join(p.xpath(".//w:t/text()", namespaces={"w": W_NS}))
            if "TÀI LIỆU THAM KHẢO" in full_txt and len(full_txt.strip()) < 30:
                in_refs = True
                continue
            if in_refs:
                continue
            # Look only at non-hyperlink runs for [digits]
            non_hl_txt = "".join(p.xpath("./w:r/w:t/text()", namespaces={"w": W_NS}))
            found = re.findall(r"\[\d+\]", non_hl_txt)
            if found:
                raw_hits.append((found, full_txt[:80]))
        print(f"Raw unlinked [k] citations in body: {len(raw_hits)}")
        if raw_hits:
            for h in raw_hits:
                print("  RAW:", h)
            raise AssertionError("Found raw unlinked [k] citations in body!")

        # Check external hyperlinks match expected 14 URLs
        ext_urls = {
            el.get("Target")
            for el in rels_xml.xpath("//r:Relationship[@TargetMode='External']", namespaces={"r": REL_NS})
        }
        expected_urls = {r["url"] for r in REFERENCES if r["url"]}
        missing_urls = sorted(expected_urls - ext_urls)
        extra_urls = sorted(ext_urls - expected_urls)
        print(f"External hyperlinks: {len(ext_urls)} found / {len(expected_urls)} expected | missing={missing_urls} | extra={extra_urls}")
        assert not missing_urls and not extra_urls, "External hyperlink mismatch!"

    print("ALL OOXML AUDIT CHECKS PASSED!")


def main():
    doc = init_document()
    build_front_matter_and_ch1(doc)
    build_ch2_part1(doc)
    build_ch2_part2(doc)
    doc.save(str(OUT_DOCX))
    print(f"Saved: {OUT_DOCX} ({OUT_DOCX.stat().st_size:,} bytes)")
    audit_docx(OUT_DOCX)


if __name__ == "__main__":
    main()
