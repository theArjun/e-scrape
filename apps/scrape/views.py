from django.db.models.functions import TruncDay
from django.http import JsonResponse
from django.shortcuts import render
from django.views import View

from icecream import ic
import logging
from .forms import ProductQueryForm
from .models import (
    PriceHistory,
    SearchQuery,
    Product,
)
from .views_logics import search_product

logger = logging.getLogger(__name__)


class ChartDataAPIView(View):

    @staticmethod
    def get(request, product_id=None):
        try:
            product = Product.objects.get(id=product_id)
            price_history = PriceHistory.objects.filter(
                product=product).annotate(
                    day=TruncDay('timestamp')).order_by('day').values_list(
                        'day', 'price', named=True)
            last_30_days = price_history[:30]
            # Shorten the date to just the day.
            data = {
                'date': [d.day.strftime('%b %d') for d in last_30_days],
                'price': [d.price for d in last_30_days],
            }
            return JsonResponse(data)
        except Product.DoesNotExist:
            return JsonResponse({'error': 'Product does not exist.'},
                                status=404)


class ChartView(View):

    @staticmethod
    def get(request, product_id=None):
        try:
            product = Product.objects.get(id=product_id)
            context = {
                'id': product.id,
                'name': product.name,
            }
            return render(request, 'scrape/chart.html', context)
        except Product.DoesNotExist:
            return JsonResponse({'error': 'Product does not exist.'},
                                status=404)


class ProductSearchView(View):
    form = ProductQueryForm
    template = 'scrape/product_search.html'

    @staticmethod
    def get_recent_searches():
        return SearchQuery.objects.all().order_by('-last_scraped_at')[:5]

    def get(self, request, *args, **kwargs):
        form = self.form()
        context = {
            'form': form,
            'recent_searches': self.get_recent_searches(),
        }
        return render(request, self.template, context)

    def post(self, request, *args, **kwargs):
        form = self.form(request.POST)
        context = {
            'form': form,
            'recent_searches': self.get_recent_searches(),
        }
        if not form.is_valid():
            ic(form.errors)
            return render(request, self.template, context)
        query = form.cleaned_data.get('query')
        site = form.cleaned_data.get('site')
        logger.info(f'Query: {query}, Site: {site}')
        if site == 'all':
            # Add error message.
            form.errors['site'] = ['Selecting all sites is not supported.']
            return render(request, self.template, context)
        search_product(site, query)
        context = {
            'form': form,
            'query': query,
            'recent_searches': self.get_recent_searches(),
        }
        return render(request, self.template, context)
