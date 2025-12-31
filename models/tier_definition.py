# -*- coding: utf-8 -*-
from odoo import api, models

class TierDefinition(models.Model):
    _inherit = "tier.definition"

    @api.model
    def _get_tier_validation_model_names(self):
        res = super(TierDefinition, self)._get_tier_validation_model_names()
        if "peminjaman.mobil" not in res:
            res.append("peminjaman.mobil")
        return res
