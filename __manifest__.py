# -*- coding: utf-8 -*-
{
    'name': "Peminjaman Mobil",
    'summary': "Manajemen Peminjaman Kendaraan Perusahaan dengan Multi-level Approval",
    'description': """
        Modul ini digunakan untuk mengelola daftar kendaraan, alur peminjaman, 
        dan multi-level approval (Manager Pemohon / SPV GA / Manager GA).
        Integrasi dengan base_tier_validation untuk tier approval otomatis.
    """,
    'author': "Dimas Danu Saputra",
    'website': "http://www.example.com",
    'category': 'Operations/Vehicle Management',
    'version': '1.0',
    
    # Dependencies
    'depends': [
        'base',
        'mail',
        'hr',
        'base_tier_validation',
        'base_tier_validation_formula',
    ],

    'data': [
        'security/security.xml',
        'security/ir.model.access.csv',
        'security/mobil_master_rules.xml',
        'data/sequence.xml',
        'data/mail_template.xml',
        'data/peminjaman_mobil_tier_demo.xml',
        'views/peminjaman_mobil_views.xml',
        'views/mobil_master_views.xml',
        'views/menuitem_views.xml',
        'report/report_peminjaman_mobil.xml',
    ],
    
    'assets': {
        'web.report_assets_common': [
            'peminjaman_mobil/static/src/img/logodpp.png',
        ],
        'web.assets_backend': [
            ('append','peminjaman_mobil/static/src/js/peminjaman_action.js',)
        ],
    },
    
    'installable': True,
    'application': True,
}
