from django.urls import reverse_lazy

BATON = {
    'MENU_ALWAYS_COLLAPSED':
        False,
    'COLLAPSABLE_USER_AREA':
        False,
    'CHANGELIST_FILTERS_FORM':
        True,
    'SITE_HEADER':
        'E-Scrape',
    'SITE_TITLE':
        'E-Scrape',
    'INDEX_TITLE':
        'E-Scrape',
    'COPYRIGHT':
        'E-Scrape @2022',
    'POWERED_BY':
        'RKD Inhouse',
    'SUPPORT_HREF':
        'mailto:support@bizbazar.com',
    'CONFIRM_UNSAVED_CHANGES':
        True,
    'SHOW_MULTIPART_UPLOADING':
        True,
    'ENABLE_IMAGES_PREVIEW':
        True,
    'CHANGELIST_FILTERS_IN_MODAL':
        True,
    'GRAVATAR_DEFAULT_IMG':
        'identicon',
    'MENU_TITLE':
        'E-Scrape Modules',
    'MESSAGES_TOASTS':
        True,
    'MENU': (
        {
            'type':
                'free',
            'label':
                'Users',
            'icon':
                'fa fa-users',
            'children': [
                {
                    'type': 'model',
                    'app': 'users',
                    'name': 'user',
                    'label': 'Users',
                    'icon': 'fas fa-users-cog',
                },
                {
                    'type': 'model',
                    'app': 'auth',
                    'name': 'group',
                    'label': 'Group',
                    'icon': 'fas fa-user-tag',
                },
            ]
        },
        {
            'type':
                'free',
            'label':
                'Scrape',
            'icon':
                'fa fa-globe',
            'children': [
                {
                    'type': 'model',
                    'app': 'scrape',
                    'name': 'searchquery',
                    'label': 'Query',
                    'icon': 'fas fa-search',
                },
                {
                    'type': 'model',
                    'app': 'scrape',
                    'name': 'product',
                    'label': 'Product',
                    'icon': 'fas fa-box',
                },
                {
                    'type': 'model',
                    'app': 'scrape',
                    'name': 'pricehistory',
                    'label': 'Price History',
                    'icon': 'fas fa-history',
                },
                {
                    'type': 'model',
                    'app': 'scrape',
                    'name': 'matchedproduct',
                    'label': 'Matched Product',
                    'icon': 'fas fa-boxes',
                },
            ]
        },
        {
            'type': 'model',
            'label': 'Vendor',
            'icon': 'fas fa-user-tie',
            'app': 'scrape',
            'name': 'vendor',
        },
        {
            'type': 'free',
            'label': 'Search Products',
            'icon': 'fas fa-search',
            'url': reverse_lazy('scrape:product_search'),
        },
    ),
}
