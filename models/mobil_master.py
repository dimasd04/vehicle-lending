# -*- coding: utf-8 -*-
from odoo import api, fields, models, _

class MobilMaster(models.Model):
    _name = 'mobil.master'
    _description = 'Master Data Kendaraan'
    _order = 'name'

    name = fields.Char(string='Nama Kendaraan', required=True)
    no_polisi = fields.Char(string='Nomor Polisi', required=True)
    jenis = fields.Selection([('mobil', 'Mobil'),('motor', 'Motor'),], string='Jenis Kendaraan', default='mobil', required=True)
    warna = fields.Char(string='Warna')
    status = fields.Selection([('ready', 'Ready'),('standby', 'Standby'),('maintenance', 'Maintenance'),('on_trip', 'Sedang Dipakai'),('returned', 'Sudah Dikembalikan'),], string='Status', default='ready', required=True)
    area = fields.Selection([('ho', 'HO'),('kaltim', 'KALTIM'),('berau', 'BERAU'),('kalsel', 'KALSEL'),('batam', 'BATAM'),], string='Area', required=True)
    image = fields.Binary(string='Foto Kendaraan')
    keterangan = fields.Text(string='Keterangan')
    peminjaman_ids = fields.One2many('peminjaman.mobil','vehicle_id',string='Riwayat Peminjaman')

    def action_view_peminjam(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': _('Histori Peminjaman - %s') % self.name,
            'res_model': 'peminjaman.mobil',
            'view_mode': 'tree,form',
            'domain': [('vehicle_id', '=', self.id)],
            'context': {'default_vehicle_id': self.id},
            'target': 'current',
        }

    def action_pinjam(self):
        return self.action_view_peminjam()
