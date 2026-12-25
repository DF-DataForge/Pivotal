import base64
import binascii
import io

from PIL import Image, ImageOps

from odoo import _, fields, models
from odoo.exceptions import UserError

# Een scan van meer pagina's is vrijwel zeker een vergissing.
MAX_SCAN_PAGES = 30
# Langste zijde in pixels: ruim genoeg voor OCR, klein genoeg voor een lichte pdf.
MAX_SCAN_SIDE = 2000
SCAN_DPI = 150


class AccountJournal(models.Model):
    _inherit = "account.journal"

    def create_document_from_scan(self, pages, name=None):
        """Maak één document aan op basis van foto's die met de camera genomen zijn.

        :param pages: lijst van base64-gecodeerde afbeeldingen, één per pagina
        :param name: optionele bestandsnaam voor de pdf
        :return: actie naar het aangemaakte document, zoals bij een upload
        """
        pdf = self._scan_pages_to_pdf(pages)
        if not name:
            now = fields.Datetime.context_timestamp(self, fields.Datetime.now())
            name = _("Scan %s", now.strftime("%Y-%m-%d %H-%M-%S"))
        if not name.lower().endswith(".pdf"):
            name += ".pdf"
        attachment = self.env["ir.attachment"].create({
            "name": name,
            "raw": pdf,
            "mimetype": "application/pdf",
        })
        return self.create_document_from_attachment(attachment.ids)

    def _scan_pages_to_pdf(self, pages):
        """Voeg de foto's samen tot één pdf met één pagina per foto."""
        if not pages:
            raise UserError(_("Er is geen foto ontvangen."))
        if len(pages) > MAX_SCAN_PAGES:
            raise UserError(_("Een scan mag hoogstens %s pagina's bevatten.", MAX_SCAN_PAGES))

        images = []
        for index, page in enumerate(pages, start=1):
            try:
                image = Image.open(io.BytesIO(base64.b64decode(page, validate=True)))
                # Telefoons bewaren de draaiing vaak enkel in de EXIF-gegevens.
                image = ImageOps.exif_transpose(image)
                image = image.convert("RGB")
            except (binascii.Error, ValueError, TypeError, OSError, Image.DecompressionBombError) as error:
                raise UserError(_("Pagina %s is geen geldige afbeelding.", index)) from error
            image.thumbnail((MAX_SCAN_SIDE, MAX_SCAN_SIDE))
            images.append(image)

        output = io.BytesIO()
        images[0].save(
            output,
            format="PDF",
            save_all=True,
            append_images=images[1:],
            resolution=SCAN_DPI,
        )
        return output.getvalue()
