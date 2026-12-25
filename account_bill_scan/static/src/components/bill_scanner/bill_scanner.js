import { Component, useRef, useState } from "@odoo/owl";
import { isMobileOS } from "@web/core/browser/feature_detection";
import { Dialog } from "@web/core/dialog/dialog";
import { _t } from "@web/core/l10n/translation";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";
import { getDataURLFromFile } from "@web/core/utils/urls";
import { standardWidgetProps } from "@web/views/widgets/standard_widget_props";

// Langste zijde in pixels van een pagina die naar de server gaat.
const MAX_SIDE = 2000;
const JPEG_QUALITY = 0.85;

/**
 * Verklein een foto en zet ze om naar JPEG, zodat de upload ook op een trage
 * mobiele verbinding vlot gaat. Lukt dat niet in de browser (bv. onbekend
 * formaat), dan gaat het originele bestand naar de server.
 *
 * @param {File} file
 * @returns {Promise<string>} data-URL van de pagina
 */
export async function fileToPage(file) {
    let bitmap;
    try {
        bitmap = await createImageBitmap(file, { imageOrientation: "from-image" });
    } catch {
        return getDataURLFromFile(file);
    }
    const scale = Math.min(1, MAX_SIDE / Math.max(bitmap.width, bitmap.height));
    const canvas = document.createElement("canvas");
    canvas.width = Math.round(bitmap.width * scale);
    canvas.height = Math.round(bitmap.height * scale);
    canvas.getContext("2d").drawImage(bitmap, 0, 0, canvas.width, canvas.height);
    bitmap.close();
    return canvas.toDataURL("image/jpeg", JPEG_QUALITY);
}

/**
 * Overzicht van de genomen foto's: pagina toevoegen, verwijderen of de
 * factuur aanmaken.
 */
export class BillScanDialog extends Component {
    static template = "account_bill_scan.BillScanDialog";
    static components = { Dialog };
    static props = {
        pages: Array,
        journalId: { type: [Number, Boolean], optional: true },
        context: { type: Object, optional: true },
        close: Function,
    };

    setup() {
        this.orm = useService("orm");
        this.action = useService("action");
        this.notification = useService("notification");
        this.fileInput = useRef("fileInput");
        this.state = useState({ pages: [...this.props.pages], busy: false });
    }

    get title() {
        return _t("Scan (%s)", this.state.pages.length);
    }

    addPage() {
        this.fileInput.el.click();
    }

    async onFileChange(ev) {
        const files = [...ev.target.files];
        ev.target.value = null;
        for (const file of files) {
            this.state.pages.push(await fileToPage(file));
        }
    }

    removePage(index) {
        this.state.pages.splice(index, 1);
        if (!this.state.pages.length) {
            this.props.close();
        }
    }

    async confirm() {
        if (this.state.busy) {
            return;
        }
        this.state.busy = true;
        let action;
        try {
            action = await this.orm.call(
                "account.journal",
                "create_document_from_scan",
                [
                    this.props.journalId ? [this.props.journalId] : [],
                    this.state.pages.map((page) => page.split(",")[1]),
                ],
                { context: this.props.context || {} }
            );
        } finally {
            this.state.busy = false;
        }
        this.props.close();
        this.action.doAction(action);
    }
}

/**
 * Knop die op een telefoon of tablet meteen de camera opent.
 */
export class BillScanner extends Component {
    static template = "account_bill_scan.BillScanner";
    static props = {
        ...standardWidgetProps,
        record: { type: Object, optional: true },
        btnClass: { type: String, optional: true },
        context: { type: Object, optional: true },
    };

    setup() {
        this.dialog = useService("dialog");
        this.fileInput = useRef("fileInput");
        this.state = useState({ busy: false });
    }

    /** Op een pc zonder camera heeft de knop geen meerwaarde boven "Upload". */
    get isVisible() {
        return isMobileOS() || this.env.isSmall;
    }

    get journalId() {
        return this.props.record ? this.props.record.resId : false;
    }

    get context() {
        // Zonder `default_*` uit de zoekcontext: die zijn bedoeld voor andere modellen.
        const context = Object.fromEntries(
            Object.entries(this.props.context || {}).filter(([key]) => !key.startsWith("default_"))
        );
        context.default_move_type = this.props.context?.default_move_type || "in_invoice";
        if (this.journalId) {
            context.default_journal_id = this.journalId;
        }
        return context;
    }

    openCamera() {
        this.fileInput.el.click();
    }

    async onFileChange(ev) {
        const files = [...ev.target.files];
        ev.target.value = null;
        if (!files.length) {
            return;
        }
        this.state.busy = true;
        let pages;
        try {
            pages = await Promise.all(files.map(fileToPage));
        } finally {
            this.state.busy = false;
        }
        this.dialog.add(BillScanDialog, {
            pages,
            journalId: this.journalId,
            context: this.context,
        });
    }
}

export const billScanner = {
    component: BillScanner,
    extractProps: ({ attrs }) => ({
        btnClass: attrs.btnClass || "btn btn-secondary",
    }),
    fieldDependencies: [{ name: "type", type: "selection" }],
};

registry.category("view_widgets").add("account_bill_scanner", billScanner);
