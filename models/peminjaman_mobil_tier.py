# -*- coding: utf-8 -*-
from odoo import models, fields

class PeminjamanMobilTier(models.Model):
    _name = 'peminjaman.mobil.tier'
    _description = 'Tier / Level Approval Peminjaman Mobil'
    _order = 'sequence asc'

    name = fields.Char(string='Name', required=True)
    sequence = fields.Integer(string='Sequence', default=1)
