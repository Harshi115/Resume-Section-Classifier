import unittest
from io import BytesIO
from classifier import ResumeSectionClassifier, to_markdown, MAX_TEXT
from documents import extract_document

class SectionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.model=ResumeSectionClassifier()

    def test_alias_and_inline_heading(self):
        rows=self.model.classify("Example Person\nSKILLS: Python, SQL\nAcademic Background\nMCA")
        self.assertEqual([row["section"] for row in rows],["Unclassified","Skills","Education"])
        self.assertEqual(rows[1]["content"],"Python, SQL")

    def test_multiple_blocks_preserve_text(self):
        rows=self.model.classify("Projects\nFirst project\nExperience\nInternship role\nProjects\nSecond project")
        self.assertEqual([row["section"] for row in rows],["Projects","Experience","Projects"])
        self.assertIn("Second project",to_markdown(rows))

    def test_ordinary_sentence_and_contact_not_headings(self):
        self.assertIsNone(self.model.identify("Built responsive apps using Python."))
        self.assertIsNone(self.model.identify("candidate@example.com"))
        self.assertIsNone(self.model.identify("• Technical Skills"))
        self.assertIsNone(self.model.identify("2025"))

    def test_uncertain_heading_stays_unclassified(self):
        result=self.model.classify("Random unrelated text\nAnother line")
        self.assertEqual(result[0]["section"],"Unclassified")
        self.assertIn("Another line",result[0]["content"])

    def test_limit(self):
        with self.assertRaises(ValueError): self.model.classify("x"*(MAX_TEXT+1))

    def test_typo_is_suggested_or_conservatively_unclassified(self):
        result=self.model.identify("Certifictions")
        if result:
            self.assertEqual(result[0],"Certifications")
            self.assertEqual(result[3],"Suggested heading (SVM)")

class DocumentTests(unittest.TestCase):
    def test_text(self):
        self.assertEqual(extract_document("resume.txt",b"Skills\nPython"),"Skills\nPython")

    def test_docx_including_tables(self):
        from docx import Document
        doc=Document()
        doc.add_heading("Skills",level=1)
        doc.add_paragraph("Python")
        table=doc.add_table(rows=1,cols=2)
        table.cell(0,0).text="SQL"
        table.cell(0,1).text="Git"
        stream=BytesIO()
        doc.save(stream)
        text=extract_document("resume.docx",stream.getvalue())
        self.assertIn("Skills",text)
        self.assertIn("SQL | Git",text)

    def test_blank_pdf_explains_ocr(self):
        from pypdf import PdfWriter
        writer=PdfWriter();writer.add_blank_page(width=300,height=300)
        buf=BytesIO();writer.write(buf)
        with self.assertRaisesRegex(ValueError,"OCR"): extract_document("resume.pdf",buf.getvalue())

    def test_reject_unsupported(self):
        with self.assertRaises(ValueError): extract_document("resume.exe",b"file")
