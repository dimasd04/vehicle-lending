odoo.define('peminjaman_mobil.peminjaman_action', function (require) {
    "use strict";

    const rpc = require('web.rpc');
    const AbstractAction = require('web.AbstractAction');
    const ActionManager = require('web.ActionManager');

    /** =============================
     * 1) BUTTON PEMINJAMAN
     * ============================== */
    $(document).on('click', '.btn-pinjam', function () {
        const vehicleId = $(this).data('vehicle-id');
        if (!vehicleId) return;

        rpc.query({
            model: 'ir.actions.act_window',
            method: 'for_xml_id',
            args: ['peminjaman_mobil', 'action_view_peminjaman_histori_filtered'],
        }).then(function (action) {
            action.context = { 'default_vehicle_id': vehicleId };
            action.target = 'current';
            const actManager = new ActionManager();
            actManager.doAction(action);
        });
    });

    /** =============================
     * 2) BUTTON STATUS MOBIL
     * ============================== */
    $(document).on('click', '.btn-status', function () {
        const vehicleId = $(this).data('vehicle-id');
        const nextState = $(this).data('next-state');
        if (!vehicleId || !nextState) return;

        rpc.query({
            model: 'mobil.master',
            method: 'write',
            args: [[vehicleId], { 'status': nextState }],
        }).then(function () {
            window.location.reload();
        });
    });


    /** =============================
     * 3) TOGGLE REVIEW PANEL (BARU)
     * ============================== */
    $(document).on('click', '.o_review_toggle', function () {

        const icon = $(this).find('.o_review_icon');
        const content = $(this).closest('.o_review_panel').find('.o_review_content');

        // toggle panel
        content.slideToggle(150);

        // toggle caret
        icon.toggleClass('fa-caret-down fa-caret-up');
    });


});
