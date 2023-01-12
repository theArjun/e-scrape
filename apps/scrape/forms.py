from django import forms


class ProductQueryForm(forms.Form):
    query = forms.CharField(label='Search', max_length=150)
    site = forms.CharField(label='Site',
                           max_length=100,
                           required=True,
                           widget=forms.HiddenInput())

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['query'].widget.attrs.update({
            'class': 'form-control',
            'type': 'search',
            'placeholder': 'Search for a product'
        })
        # Add ID to site.
        self.fields['site'].widget.attrs.update({'id': 'site'})

    def clean_query(self):
        if query := self.cleaned_data.get('query'):
            return query
        else:
            raise forms.ValidationError('Please enter a search term')

    def clean_site(self):
        if site := self.cleaned_data.get('site'):
            return site
        else:
            raise forms.ValidationError('Please select a site')

class MatchForm(forms.Form):
    match_id = forms.CharField(label='Match ID', max_length=150)
    product_id = forms.CharField(label='Product ID', max_length=150)

    def clean_match_id(self):
        if match_id := self.cleaned_data.get('match_id'):
            return match_id
        else:
            raise forms.ValidationError('Please enter a valid Match ID')

    def clean_product_id(self):
        if product_id := self.cleaned_data.get('product_id'):
            return product_id
        else:
            raise forms.ValidationError('Please enter a valid Product ID')