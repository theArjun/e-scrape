import logging
# import sys     
# print(sys.setrecursionlimit(10000))

from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models.functions import TruncDay
from django.http import (
    HttpResponseRedirect,
    JsonResponse,
)
from django.shortcuts import render
from django.urls import reverse_lazy
from django.views import View

from icecream import ic

from .forms import ProductQueryForm
from .forms import MatchForm
from .models import (
    PriceHistory,
    Product,
    ProductSearchQuery,
    SearchQuery,
    Match,
    MatchedProduct,
)
from .logics import search_product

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


class ProductSearchView(LoginRequiredMixin, View):
    form = ProductQueryForm
    template = 'scrape/search.html'

    @staticmethod
    def get_recent_searches():
        return SearchQuery.objects.filter(
            is_searched=True).order_by('-last_scraped_at')[:5]

    def get(self, request, *args, **kwargs):
        # sourcery skip: use-named-expression
        form = self.form()
        context = {
            'form': form,
            'recent_searches': self.get_recent_searches(),
        }

        # Fetch the query from the url.
        query = request.GET.get('query')
        if not query:
            return render(request, self.template, {
                **context,
                'no_query': True
            })
        last_search: SearchQuery = SearchQuery.objects.filter(
            query=query).first()
        if not last_search:
            # Get last scraped search query.
            last_search: SearchQuery = SearchQuery.objects.all().order_by(
                '-last_scraped_at').first()

        empty_queryset = Product.objects.none()
        daraz_products = empty_queryset
        amazon_products = empty_queryset
        sastodeal_products = empty_queryset
        bizbazar_products = empty_queryset
        if last_search:
            product_search_queries = ProductSearchQuery.objects.filter(
                search_query=last_search).select_related('product')
            daraz_products = product_search_queries.filter(
                product__ecommerce_site=Product.EcommerceSite.DARAZ).order_by('search_index')[:10]
            amazon_products = product_search_queries.filter(
                product__ecommerce_site=Product.EcommerceSite.AMAZON).order_by('search_index')[:10]
            sastodeal_products = product_search_queries.filter(
                product__ecommerce_site=Product.EcommerceSite.SASTODEAL).order_by('search_index')[:10]
            bizbazar_products = product_search_queries.filter(
                product__ecommerce_site=Product.EcommerceSite.BIZBAZAR).order_by('search_index')[:10]

        context['daraz_products'] = daraz_products
        context['amazon_products'] = amazon_products
        context['sastodeal_products'] = sastodeal_products
        context['bizbazar_products'] = bizbazar_products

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
        try:
            if site == 'all':
                for site in Product.EcommerceSite:
                    search_product(site.lower(), query)
            else:
                if site == 'daraz_plus':
                    search_product('daraz', query, plus=True)
                else:
                    search_product(site, query)
            return HttpResponseRedirect(reverse_lazy('scrape:product_search') + '?query=' + query)
        except Exception as e:
            logger.error(e)
            return render(request, self.template, context)

class MatchView(LoginRequiredMixin, View):
    form = MatchForm
    template = 'scrape/match.html'

    def get(self, request, id):
        form = self.form()
        context = {
            'form': form,
        }
        context['id'] = id
        products = []
        match = Match.objects.filter(id = id).first()
        matched_products = MatchedProduct.objects.filter(match = match)
        for x in range(len(matched_products)):
            if (matched_products[x].product_one in products) != True:
                products.append(matched_products[x].product_one)
            if (matched_products[x].product_two in products) != True:
                products.append(matched_products[x].product_two)
        context['match'] = match
        context['products'] = products
        context['i'] = 1
        return render(request, self.template, context)