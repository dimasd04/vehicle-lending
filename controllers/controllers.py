# -*- coding: utf-8 -*-
# from odoo import http


# class PeminjamanMobil(http.Controller):
#     @http.route('/peminjaman_mobil/peminjaman_mobil/', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/peminjaman_mobil/peminjaman_mobil/objects/', auth='public')
#     def list(self, **kw):
#         return http.request.render('peminjaman_mobil.listing', {
#             'root': '/peminjaman_mobil/peminjaman_mobil',
#             'objects': http.request.env['peminjaman_mobil.peminjaman_mobil'].search([]),
#         })

#     @http.route('/peminjaman_mobil/peminjaman_mobil/objects/<model("peminjaman_mobil.peminjaman_mobil"):obj>/', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('peminjaman_mobil.object', {
#             'object': obj
#         })
