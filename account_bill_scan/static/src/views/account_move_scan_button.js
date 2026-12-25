import { patch } from "@web/core/utils/patch";
import { AccountMoveKanbanController } from "@account/views/account_move_kanban/account_move_kanban_controller";
import { AccountMoveListController } from "@account/views/account_move_list/account_move_list_controller";
import { BillScanner } from "../components/bill_scanner/bill_scanner";

// Scanknop naast "Upload" in de lijst en de kanban van leveranciersfacturen.
for (const Controller of [AccountMoveListController, AccountMoveKanbanController]) {
    patch(Controller, {
        components: { ...Controller.components, BillScanner },
    });
    patch(Controller.prototype, {
        setup() {
            super.setup();
            this.showScanButton = ["in_invoice", "in_receipt"].includes(
                this.props.context.default_move_type
            );
        },
    });
}
