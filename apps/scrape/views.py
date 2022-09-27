from django.shortcuts import render
from django.views import View

from .forms import ProductQueryForm


class ProductSearchView(View):

    def get(self, request, *args, **kwargs):
        form = ProductQueryForm()
        context = {'form': form}
        return render(request, 'scrape/product_search.html', context)
