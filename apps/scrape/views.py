from django.shortcuts import render
from django.views import View

from .forms import ProductQueryForm


class ProductSearchView(View):
    form = ProductQueryForm
    template = 'scrape/product_search.html'

    def get(self, request, *args, **kwargs):
        form = self.form()
        context = {'form': form}
        return render(request, self.template, context)

    def post(self, request, *args, **kwargs):
        form = self.form(request.POST)
        if not form.is_valid():
            context = {'form': form}
            return render(request, self.template, context)
        query = form.cleaned_data.get('query')
        context = {'form': form, 'query': query}
        return render(request, self.template, context)
