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
from rest_framework import viewsets
from rest_framework.response import Response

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
from ecommerce import pipelines
from .serializer import MatchSerializer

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

    def get_old_price(self, product):
        price_history = PriceHistory.objects.filter(product_id = product).order_by('-timestamp').first()
        return float(price_history.price)
    
    def get_diff_per(self, price, old_price):
        if old_price > price:
            difference = old_price - price
        else:
            difference = price - old_price
        return difference    

    def get(self, request, id):
        form = self.form()
        context = {
            'form': form,
        }
        context['id'] = id
        products = []
        diff_per = 0
        match = Match.objects.filter(id = id).first()
        matched_products = MatchedProduct.objects.filter(match = match)
        for match_product in matched_products:
            if(match_product.is_match != False):
                if (match_product.product_one in products) != True:
                    if match_product.product_one.brand != None:
                        match_product.product_one.brand = pipelines.getBrandName(match_product.product_one.brand, match_product.product_one.ecommerce_site)
                    
                    old_price = self.get_old_price(match_product.product_one)
                    price = float(match_product.product_one.price)
                    
                    if old_price != price:
                        match_product.product_one.old_price = old_price
                        diff_per = self.get_diff_per(price, old_price)
                    match_product.product_one.diff_per = diff_per
                    products.append(match_product.product_one)
                if (match_product.product_two in products) != True:
                    if match_product.product_two.brand != None:
                        match_product.product_two.brand = pipelines.getBrandName(match_product.product_two.brand, match_product.product_two.ecommerce_site)
                    
                    old_price = self.get_old_price(match_product.product_two)
                    price = float(match_product.product_two.price)
                    if old_price != price:
                        match_product.product_two.old_price = old_price
                        diff_per = self.get_diff_per(price, old_price)
                    match_product.product_two.diff_per = diff_per
                    products.append(match_product.product_two)
            
        context['match'] = match
        context['products'] = products
        return render(request, self.template, context)
    
    def post(self, request, *args, **kwargs):
        form = self.form(request.POST)
        context = {
            'form': form,
        }
        if not form.is_valid():
            ic(form.errors)
            return render(request, self.template, context)
        match_id = form.cleaned_data.get('match_id')
        product_id = form.cleaned_data.get('product_id')
        try:
            match = Match.objects.filter(id = match_id).first()
            product = Product.objects.filter(id = product_id).first()
            match_products = MatchedProduct.objects.filter(match = match)
            match_products_one = match_products.filter(product_one = product)
            match_products_two = match_products.filter(product_two = product)
            if len(match_products_one) > 0:
                for product_one in match_products_one:
                    product_one.is_match = False
                    product_one.save()
            if len(match_products_two) > 0:
                for product_two in match_products_two:
                    product_two.is_match = False
                    product_two.save()
            return HttpResponseRedirect(match_id)
        except Exception as e:
            logger.error(e)
            return render(request, self.template, context)

class MatchViewSet(viewsets.ModelViewSet):
    queryset = Match.objects.all()
    serializer_class = MatchSerializer

    def get(self, request, id):
        queryset = Match.objects.filter(id = id)
        return Response({"Message": "You got here"})

    # def post(self, request, id):
    #     queryset = Match.objects.all()
    #     return Response({"Message": "You got here"}