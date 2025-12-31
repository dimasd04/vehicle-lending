# -*- coding: utf-8 -*-
from odoo import api, fields, models, _

class PeminjamanMobilReview(models.Model):
    _name = "peminjaman.mobil.review"
    _description = "History Approval Peminjaman Mobil"
    _order = "sequence asc"

    peminjaman_id = fields.Many2one("peminjaman.mobil", required=True, ondelete="cascade")
    approve_by = fields.Many2one("res.users", string="Approved By")
    approve_date = fields.Datetime(default=fields.Datetime.now)
    note = fields.Char()
    sequence = fields.Integer()
    state = fields.Char(string="Stage")
