# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from odoo.exceptions import UserError
from datetime import datetime
import pytz

class PeminjamanMobilReview(models.Model):
    _name = 'peminjaman.mobil.review'
    _description = 'Review / Validation History for Peminjaman Mobil'
    _order = 'sequence asc'

    sequence = fields.Integer(default=1)
    approve_sequence = fields.Integer(default=1)
    peminjaman_id = fields.Many2one('peminjaman.mobil', ondelete='cascade', string="Peminjaman", required=True)
    requested_by = fields.Many2one('res.users', string="Requested By")
    todo_by = fields.Many2one('res.users', string="Todo By")
    done_by = fields.Many2one('res.users', string="Done By")
    description = fields.Char()
    status = fields.Selection([('waiting', 'Waiting'),('approved', 'Approved'),('refused', 'Refused')],default='waiting')
    validation_date = fields.Datetime(string="Validation Date")
    comment = fields.Text()
    model = fields.Char(default='peminjaman.mobil', readonly=True)
    requested_by_name = fields.Char(related='requested_by.name', store=True, readonly=True)
    todo_by_name = fields.Char(related='todo_by.name', store=True, readonly=True)
    done_by_name = fields.Char(related='done_by.name', store=True, readonly=True)


class PeminjamanMobil(models.Model):
    _name = 'peminjaman.mobil'
    _description = 'Peminjaman Kendaraan'
    _rec_name = 'no_peminjaman'
    _order = 'id desc'

    company_id = fields.Many2one('res.company',string='Company',default=lambda self: self.env.company,required=True,readonly=True)
    no_peminjaman = fields.Char(string="No. Peminjaman", readonly=True, copy=False, default='New', index=True)
    peminjam_id = fields.Many2one('res.users', string='Pemohon', required=True)
    department_id = fields.Many2one(related='peminjam_id.department_id', store=True)
    vehicle_id = fields.Many2one('mobil.master', required=True)
    sopir_id = fields.Many2one('res.users')

    tanggal_berangkat = fields.Datetime()
    tanggal_kembali = fields.Datetime()
    jam_berangkat_local = fields.Char(string="Jam Berangkat",compute="_compute_local_time",store=False)
    jam_kembali_local = fields.Char(string="Jam Kembali",compute="_compute_local_time",store=False)

    tujuan = fields.Char()
    wilayah = fields.Char()
    keperluan = fields.Text()
    catatan = fields.Text()

    km_awal = fields.Float()
    km_akhir = fields.Float()
    jarak_tempuh = fields.Float(compute="_compute_total_km", store=True)

    # NOTE: these are res.users (login users) so approval checks compare with uid
    manager_dept_id = fields.Many2one('res.users', string="Manager Dept")
    spv_ga_id = fields.Many2one('res.users', string="SPV GA")
    manager_ga_id = fields.Many2one('res.users', string="Manager GA")

    employee_id = fields.Many2one('hr.employee', compute='_compute_employee', store=True)
    review_ids = fields.One2many('peminjaman.mobil.review', 'peminjaman_id', string="Reviews", readonly=True)
    reviewer_ids = fields.Many2many('res.users', compute='_compute_reviewer_ids', store=False)

    show_reviews = fields.Boolean(default=False)

    state = fields.Selection([
        ('draft', 'Draft'),
        ('submitted', 'Submitted'),
        ('manager_dept_approved', 'Manager Dept Approved'),
        ('spv_ga_approved', 'SPV GA Approved'),
        ('manager_ga_approved', 'Manager GA Approved'),
        ('on_trip', 'Sedang Dipakai'),
        ('returned', 'Sudah Dikembalikan'),
        ('rejected', 'Rejected')],
        default='draft'
    )

    vehicle_status = fields.Selection([
        ('standby', 'Standby'),
        ('on_trip', 'Sedang Dipakai'),
        ('returned', 'Sudah Dikembalikan')],
        compute='_compute_vehicle_status',
        store=True
    )

    # UI permission helpers
    can_manager_dept_approve = fields.Boolean(compute='_compute_can_approve')
    can_spv_ga_approve = fields.Boolean(compute='_compute_can_approve')
    can_manager_ga_approve = fields.Boolean(compute='_compute_can_approve')
    can_submit = fields.Boolean(compute='_compute_can_submit')
    can_start_trip = fields.Boolean(compute='_compute_can_actions', store=False)
    can_return = fields.Boolean(compute='_compute_can_actions', store=False)

    def _get_roman_month(self):
        rom = {1: "I", 2: "II", 3: "III", 4: "IV", 5: "V", 6: "VI", 7: "VII", 8: "VIII", 9: "IX",
               10: "X", 11: "XI", 12: "XII"}
        return rom[datetime.today().month]

    @api.model
    def create(self, vals):
        if vals.get('no_peminjaman') in (None, False, '', 'New'):
            seq = self.env['ir.sequence'].next_by_code('peminjaman.mobil.seq') or '0000'
            rom = self._get_roman_month()
            year = datetime.today().year
            vals['no_peminjaman'] = f"DPP/PPK/{rom}/{year}/{seq[-4:]}"
        rec = super().create(vals)
        # Fill approvers right after create, so the form shows correct approvers
        rec._fill_approvers()
        rec._update_vehicle_status()
        return rec

    def _fill_approvers(self):
        ADMIN_IDS = (1,)

        # Lookup group
        group_manager_dept = self.env.ref('your_module_name.group_manager_dept', raise_if_not_found=False)
        group_spv_ga = self.env.ref('your_module_name.group_spv_ga', raise_if_not_found=False)
        group_manager_ga = self.env.ref('your_module_name.group_manager_ga', raise_if_not_found=False)

        for rec in self:

            # 1) MANAGER DEPT — ambil dari HR Employee Manager
            if not rec.manager_dept_id:
                emp = self.env['hr.employee'].sudo().search([('user_id', '=', rec.peminjam_id.id)], limit=1)

                if emp and emp.department_id and emp.department_id.manager_id:
                    manager_user = emp.department_id.manager_id.user_id

                    if manager_user and manager_user.id not in ADMIN_IDS:
                        rec.manager_dept_id = manager_user
                    else:
                        # fallback group
                        if group_manager_dept:
                            fallback = self.env['res.users'].sudo().search([
                                ('groups_id', 'in', group_manager_dept.id),
                                ('id', 'not in', ADMIN_IDS)
                            ], limit=1)
                            if fallback:
                                rec.manager_dept_id = fallback

            # 2) SPV GA — ambil dari group SPV GA
            if not rec.spv_ga_id and group_spv_ga:
                spv_user = self.env['res.users'].sudo().search([
                    ('groups_id', 'in', group_spv_ga.id),
                    ('id', 'not in', ADMIN_IDS)
                ], limit=1)
                if spv_user:
                    rec.spv_ga_id = spv_user

            # 3) MANAGER GA — ambil dari group Manager GA
            if not rec.manager_ga_id and group_manager_ga:
                mgr_user = self.env['res.users'].sudo().search([
                    ('groups_id', 'in', group_manager_ga.id),
                    ('id', 'not in', ADMIN_IDS)
                ], limit=1)
                if mgr_user:
                    rec.manager_ga_id = mgr_user

    # COMPUTE
    @api.depends('km_awal', 'km_akhir')
    def _compute_total_km(self):
        for rec in self:
            rec.jarak_tempuh = max((rec.km_akhir or 0) - (rec.km_awal or 0), 0)

    @api.depends('peminjam_id')
    def _compute_employee(self):
        for rec in self:
            emp = self.env['hr.employee'].sudo().search([('user_id', '=', rec.peminjam_id.id)], limit=1)
            rec.employee_id = emp.id if emp else False

    @api.depends('peminjam_id', 'state')
    def _compute_can_submit(self):
        uid = self.env.uid
        for rec in self:
            rec.can_submit = (
                rec.state == 'draft'
                and rec.peminjam_id.id == uid)

    @api.depends('manager_dept_id', 'spv_ga_id', 'manager_ga_id', 'state')
    def _compute_can_approve(self):
        uid = self.env.uid
        for rec in self:
            rec.can_manager_dept_approve = (rec.state == 'submitted' and rec.manager_dept_id and rec.manager_dept_id.id == uid)
            rec.can_spv_ga_approve = (rec.state == 'manager_dept_approved' and rec.spv_ga_id and rec.spv_ga_id.id == uid)
            rec.can_manager_ga_approve = (rec.state == 'spv_ga_approved' and rec.manager_ga_id and rec.manager_ga_id.id == uid)

    @api.depends('state')
    def _compute_can_actions(self):
        uid = self.env.uid
        for rec in self:
            rec.can_start_trip = (rec.state == 'manager_ga_approved' and rec.peminjam_id and rec.peminjam_id.id == uid)
            rec.can_return = (rec.state == 'on_trip' and rec.peminjam_id and rec.peminjam_id.id == uid)

    @api.depends('review_ids.todo_by')
    def _compute_reviewer_ids(self):
        for rec in self:
            rec.reviewer_ids = rec.review_ids.mapped('todo_by')

    @api.depends('state')
    def _compute_vehicle_status(self):
        for rec in self:
            if rec.state in ('draft', 'submitted', 'manager_dept_approved', 'spv_ga_approved', 'manager_ga_approved'):
                rec.vehicle_status = 'standby'
            elif rec.state == 'on_trip':
                rec.vehicle_status = 'on_trip'
            elif rec.state == 'returned':
                rec.vehicle_status = 'returned'
            else:
                rec.vehicle_status = 'standby'

    # VEHICLE STATUS SYNC TO MASTER
    def _update_vehicle_status(self):
        for rec in self:
            if not rec.vehicle_id:
                continue
            if rec.state in ['draft', 'submitted', 'manager_dept_approved', 'spv_ga_approved', 'manager_ga_approved']:
                target = 'standby'
            elif rec.state == 'on_trip':
                target = 'on_trip'
            elif rec.state == 'returned':
                target = 'returned'
            else:
                target = 'standby'
            try:
                rec.vehicle_id.sudo().write({'status': target})
            except Exception:
                pass

    def action_print_form(self):
        return self.env.ref('peminjaman_mobil.action_report_peminjaman_mobil').report_action(self)
    
    # REVIEW LOG helpers
    def _create_review_line(self, vals):
        """Create review line using sudo() to avoid ACL issues when users submit."""
        self.ensure_one()
        data = dict(vals)
        data.setdefault('peminjaman_id', self.id)
        data.setdefault('approve_sequence', len(self.review_ids) + 1)
        data.setdefault('sequence', max(self.review_ids.mapped('sequence') or [0]) + 1)
        data.setdefault('requested_by', self.env.uid)
        # ensure todo_by is plain id or False
        if 'todo_by' in data and isinstance(data.get('todo_by'), models.BaseModel):
            data['todo_by'] = data['todo_by'].id
        return self.env['peminjaman.mobil.review'].sudo().create(data)

    def _approve_common(self, label, comment, next_user=False):
        self.ensure_one()
        next_user_id = False
        if hasattr(next_user, 'id'):
            next_user_id = next_user.id
        elif isinstance(next_user, int):
            next_user_id = next_user
        self._create_review_line({
            'requested_by': self.env.uid,
            'description': label,
            'status': 'approved',
            'done_by': self.env.uid,
            'validation_date': fields.Datetime.now(),
            'comment': comment,
            'todo_by': next_user_id or False
        })

    # ACTIONS
    def action_submit(self):
        self.ensure_one()
        if not self.vehicle_id:
            raise UserError(_("Pilih kendaraan terlebih dahulu."))

        # refresh approvers using current HR configuration and persist them
        self._fill_approvers()
        if not self.manager_dept_id:
            raise UserError(_("Manager Department pemohon belum tersedia. Mintalah admin mengisi 'Manager' pada Department pemohon atau konfigurasi group 'Dept Manager'."))

        # set state and update status
        self.write({'state': 'submitted'})
        self._update_vehicle_status()

        # create initial review with todo assigned to manager_dept_id
        self._create_review_line({
            'requested_by': self.env.uid,
            'description': "Request approval",
            'status': 'waiting',
            'todo_by': self.manager_dept_id.id if self.manager_dept_id else False,
        })
        return True

    def action_manager_dept_approve(self, comment=None):
        self.ensure_one()
        if self.state != 'submitted':
            raise UserError(_("Belum siap untuk approval Manager Dept"))
        if not self.manager_dept_id or self.env.uid != self.manager_dept_id.id:
            raise UserError(_("Anda bukan Manager Dept pemohon."))
        self._approve_common(_("Approved by Manager Dept"), comment, self.spv_ga_id)
        self.write({'state': 'manager_dept_approved'})
        self._update_vehicle_status()
        return True

    def action_spv_ga_approve(self, comment=None):
        self.ensure_one()
        if self.state != 'manager_dept_approved':
            raise UserError(_("Belum siap untuk approval SPV GA"))
        if not self.spv_ga_id or self.env.uid != self.spv_ga_id.id:
            raise UserError(_("Anda bukan SPV GA yang ditetapkan."))
        self._approve_common(_("Approved by SPV GA"), comment, self.manager_ga_id)
        self.write({'state': 'spv_ga_approved'})
        self._update_vehicle_status()
        return True

    def action_manager_ga_approve(self, comment=None):
        self.ensure_one()
        if self.state != 'spv_ga_approved':
            raise UserError(_("Belum siap untuk approval Manager GA"))
        if not self.manager_ga_id or self.env.uid != self.manager_ga_id.id:
            raise UserError(_("Anda bukan Manager GA."))
        self._approve_common(_("Approved by Manager GA"), comment)
        self.write({'state': 'manager_ga_approved'})
        self._update_vehicle_status()
        return True

    def action_start_trip(self):
        self.ensure_one()
        if self.state != 'manager_ga_approved':
            raise UserError(_("Belum disetujui Manager GA."))
        if self.env.uid != (self.peminjam_id.id if self.peminjam_id else None):
            raise UserError(_("Hanya pemohon yang dapat memulai perjalanan."))
        self.write({'state': 'on_trip'})
        self._update_vehicle_status()
        return True

    def action_return(self):
        self.ensure_one()
        if self.state != 'on_trip':
            raise UserError(_("Kendaraan belum dalam perjalanan."))
        if self.env.uid != (self.peminjam_id.id if self.peminjam_id else None):
            raise UserError(_("Hanya pemohon yang dapat mengakhiri perjalanan."))
        self.write({'state': 'returned'})
        self._update_vehicle_status()
        return True

    def action_refuse(self, comment=None):
        self.ensure_one()
        self._create_review_line({
            'requested_by': self.env.uid,
            'description': "Refused",
            'status': 'refused',
            'done_by': self.env.uid,
            'validation_date': fields.Datetime.now(),
            'comment': comment,
            'todo_by': False,
        })
        self.write({'state': 'rejected'})
        self._update_vehicle_status()
        return True

    def action_toggle_show_reviews(self):
        for rec in self:
            rec.show_reviews = not rec.show_reviews
        return True
    
    @api.depends('tanggal_berangkat', 'tanggal_kembali')
    def _compute_local_time(self):
        tz = pytz.timezone('Asia/Jakarta')
        for rec in self:
            # ===== JAM BERANGKAT =====
            if rec.tanggal_berangkat:
                dt_utc = rec.tanggal_berangkat.replace(tzinfo=pytz.utc)
                dt_local = dt_utc.astimezone(tz)
                rec.jam_berangkat_local = dt_local.strftime('%H:%M:%S')
            else:
                rec.jam_berangkat_local = ''

            # ===== JAM KEMBALI =====
            if rec.tanggal_kembali:
                dt_utc = rec.tanggal_kembali.replace(tzinfo=pytz.utc)
                dt_local = dt_utc.astimezone(tz)
                rec.jam_kembali_local = dt_local.strftime('%H:%M:%S')
            else:
                rec.jam_kembali_local = ''




