from django import forms


class ProductQueryForm(forms.Form):
    query = forms.CharField(label='Search', max_length=150)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['query'].widget.attrs.update({
            'class': 'form-control',
            'type': 'search',
            'placeholder': 'Search for a product'
        })

    def clean_query(self):
        if query := self.cleaned_data.get('query'):
            return query
        else:
            raise forms.ValidationError('Please enter a search term')
