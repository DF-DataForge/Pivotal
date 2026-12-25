import base64
import io

from PIL import Image

from odoo.exceptions import UserError
from odoo.tests import tagged
from odoo.tools.pdf import PdfFileReader

from odoo.addons.account.tests.common import AccountTestInvoicingCommon


def _photo(width=600, height=1600, color="white", image_format="JPEG"):
    """Een foto zoals de camera van een telefoon ze aanlevert, in base64."""
    output = io.BytesIO()
    Image.new("RGB", (width, height), color).save(output, format=image_format)
    return base64.b64encode(output.getvalue()).decode()


@tagged("post_install", "-at_install")
class TestBillScan(AccountTestInvoicingCommon):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.journal = cls.company_data["default_journal_purchase"]

    def _scan(self, pages, **kwargs):
        action = self.journal.with_context(
            default_move_type="in_invoice", default_journal_id=self.journal.id,
        ).create_document_from_scan(pages, **kwargs)
        return self.env["account.move"].search(action["domain"])

    def _pdf_of(self, move):
        attachment = self.env["ir.attachment"].search([
            ("res_model", "=", "account.move"), ("res_id", "=", move.id),
        ])
        self.assertEqual(len(attachment), 1)
        self.assertEqual(attachment.mimetype, "application/pdf")
        return attachment

    def test_single_photo_creates_draft_bill(self):
        move = self._scan([_photo()])

        self.assertEqual(len(move), 1)
        self.assertEqual(move.move_type, "in_invoice")
        self.assertEqual(move.journal_id, self.journal)
        self.assertEqual(move.state, "draft")
        attachment = self._pdf_of(move)
        self.assertEqual(PdfFileReader(io.BytesIO(attachment.raw)).getNumPages(), 1)

    def test_multiple_photos_become_one_bill(self):
        move = self._scan([_photo(), _photo(color="gray"), _photo(image_format="PNG")])

        self.assertEqual(len(move), 1, "Alle pagina's horen in één factuur")
        attachment = self._pdf_of(move)
        self.assertEqual(PdfFileReader(io.BytesIO(attachment.raw)).getNumPages(), 3)

    def test_action_opens_the_new_bill(self):
        action = self.journal.with_context(
            default_move_type="in_invoice",
        ).create_document_from_scan([_photo()])

        self.assertEqual(action["res_model"], "account.move")
        self.assertEqual(action["view_mode"], "form")
        self.assertTrue(action["res_id"])

    def test_file_name(self):
        move = self._scan([_photo()], name="Ticket bakker")
        self.assertEqual(self._pdf_of(move).name, "Ticket bakker.pdf")

        move = self._scan([_photo()])
        self.assertRegex(self._pdf_of(move).name, r"^Scan \d{4}-\d{2}-\d{2} \d{2}-\d{2}-\d{2}\.pdf$")

    def test_large_photo_is_downscaled(self):
        pdf = self.journal._scan_pages_to_pdf([_photo(width=3000, height=4000)])

        page = PdfFileReader(io.BytesIO(pdf)).getPage(0)
        # 2000 px op 150 dpi = 960 punten.
        self.assertAlmostEqual(float(page.mediaBox.getHeight()), 960, delta=1)
        self.assertAlmostEqual(float(page.mediaBox.getWidth()), 720, delta=1)

    def test_invalid_input_is_refused(self):
        with self.assertRaises(UserError):
            self._scan([])
        with self.assertRaises(UserError):
            self._scan(["dit is geen base64!"])
        with self.assertRaises(UserError):
            self._scan([base64.b64encode(b"geen afbeelding").decode()])
        with self.assertRaises(UserError):
            self._scan([_photo(width=10, height=10)] * 31)
