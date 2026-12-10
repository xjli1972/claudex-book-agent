# {{TITLE}}

*{{SUBTITLE}}*, by {{AUTHOR}}.

An independent technical study of the open-source [{{SOURCE_NAME}}]({{SOURCE_URL}}) repository at
commit `{{COMMIT}}` ({{COMMIT_DATE}}). Not affiliated with or endorsed by {{OWNER}}. Code excerpts
are from the {{SOURCE_NAME}} repository, Copyright {{OWNER}}, used under the {{LICENSE}}.

![Cover](cover-preview.png)

## Read it

| Format | File |
|---|---|
| EPUB 3 | `dist/{{SLUG}}.epub` |
| PDF | `dist/{{SLUG}}.pdf` |
| Word | `dist/{{SLUG}}.docx` (update the table of contents field after opening) |

## Build

```bash
npm install                      # headless browser for diagrams and the PDF
bash tools/check_chapter.sh book/ch*.md
bash assets/build_epub.sh && bash assets/build_pdf.sh && bash assets/build_docx.sh
```

Made with [claudex-book-agent](https://github.com/xjli1972/claudex-book-agent).
