"""Build assets/reference.docx: Pandoc's default reference plus the book's callout styles.

Adds shaded, left-ruled paragraph styles for the callout divs, puts Heading 1 on a new page,
and sets the body and heading fonts. Run from the book root: python3 -I assets/make_reference_docx.py
"""
import subprocess
import zipfile
from pathlib import Path

OUT = Path("assets/reference.docx")
W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"

CALLOUTS = {  # style name: (fill, rule color)
    "Big Idea": ("FBEFEA", "C8102E"),
    "Status Box": ("EEF3F8", "2A78D6"),
    "Note Box": ("F3F3F1", "6B6B6B"),
    "Pitfall Box": ("FFF4E5", "EB6834"),
    "Try It Box": ("ECF7F1", "1BAF7A"),
}


def callout_style(name, fill, rule):
    sid = name.replace(" ", "")
    return (
        f'<w:style w:type="paragraph" w:customStyle="1" w:styleId="{sid}">'
        f'<w:name w:val="{name}"/><w:basedOn w:val="Normal"/><w:qFormat/>'
        f'<w:pPr><w:pBdr><w:left w:val="single" w:sz="24" w:space="8" w:color="{rule}"/></w:pBdr>'
        f'<w:shd w:val="clear" w:color="auto" w:fill="{fill}"/>'
        f'<w:spacing w:before="60" w:after="60"/><w:ind w:left="240" w:right="240"/></w:pPr>'
        f'</w:style>'
    )


def main():
    tmp = OUT.with_suffix(".tmp.docx")
    subprocess.run(["pandoc", "-o", str(tmp), "--print-default-data-file", "reference.docx"], check=True)
    with zipfile.ZipFile(tmp) as zin:
        items = {n: zin.read(n) for n in zin.namelist()}
    styles = items["word/styles.xml"].decode("utf-8")
    # Heading 1 starts a new page.
    marker = 'w:styleId="Heading1">'
    i = styles.index(marker)
    j = styles.index("<w:pPr>", i) + len("<w:pPr>")
    styles = styles[:j] + "<w:pageBreakBefore/>" + styles[j:]
    # Fonts: Palatino-like body, Avenir-like headings, with safe fallbacks in Word.
    styles = styles.replace('<w:rFonts w:asciiTheme="minorHAnsi"', '<w:rFonts w:ascii="Palatino Linotype" w:hAnsi="Palatino Linotype" w:asciiTheme="minorHAnsi"', 1)
    extra = "".join(callout_style(n, f, r) for n, (f, r) in CALLOUTS.items())
    styles = styles.replace("</w:styles>", extra + "</w:styles>")
    items["word/styles.xml"] = styles.encode("utf-8")
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as zout:
        for n, b in items.items():
            zout.writestr(n, b)
    tmp.unlink()
    print("wrote", OUT)


if __name__ == "__main__":
    main()
