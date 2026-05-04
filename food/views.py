from django.shortcuts import render
from django.http import HttpResponse
from .models import Item
from django.template import loader

# Create your views here.
def index(request):
    items = Item.objects.all()
    temp = loader.get_template('food/index.html')
    context = {
           'items':items,
    }
    return HttpResponse(temp.render(context,request))


def items(request):
    items = Item.objects.all()
    context = {
        'items':items,
    }
    return render(request,'food/index.html',context)

def swap(request):
    return HttpResponse("this is swap page")

def details(request,item_id):
    items = Item.objects.get(pk=item_id)
    context = {
        'items':items,
    }
    return render(request,'food/details.html',context)