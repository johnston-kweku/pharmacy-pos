from django.shortcuts import render, get_object_or_404, redirect
from django.template.loader import render_to_string
from django.http import JsonResponse
from django.db.models import Sum
from django.db.models import Q
from django.db import transaction
from django.views.decorators.http import require_POST
from django.db.models import F
from user.models import User
from .forms import DrugUpdateForm, DrugForm
from django.contrib import messages
from .models import Drug, Sale, StockEntry, SaleItem, Customer
from user.decorators import role_required
from datetime import datetime


@role_required('MANAGER')
def manager_dashboard(request):
    if request.user.role != request.user.Role.MANAGER and request.user.role != request.user.Role.ADMIN:
        return render(request, 'crack/forbidden.html')
    
    drugs = Drug.objects.all()
    total_drugs = drugs.count()
    total_inventory = drugs.aggregate(total=Sum('inventory'))['total'] or 0
    low_stock_drugs = drugs.filter(inventory__lt=10)
    low_stock_drugs_count = low_stock_drugs.count()
    recent_stock = StockEntry.objects.select_related('drug', 'added_by').order_by('-date_added')[:5]

    context = {
        'drug':drugs,
        'total_drugs':total_drugs,
        'total_inventory':total_inventory,
        'low_stock_drugs':low_stock_drugs,
        'low_stock_drugs_count':low_stock_drugs_count,
        'recent_stock':recent_stock
    }
    
    return render(request, 'crack/manager_dashboard.html', context)

@role_required('MANAGER')
def drug_list(request):
    query = request.GET.get('q', '')
    drugs = Drug.objects.all().order_by('name')

    if query:
        drugs = drugs.filter(Q(name__icontains=query))

    # 🔥 HANDLE UPDATE
    if request.method == 'POST':
        drug = get_object_or_404(Drug, pk=request.POST.get('drug_id'))
        form = DrugUpdateForm(request.POST, instance=drug)

        if form.is_valid():
            form.save()

            # ✅ If request came from AJAX
            if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                return JsonResponse({'success': True})

            # fallback (normal form submit)
            return redirect('crack:drug_list')

        # If form invalid
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return JsonResponse({'success': False, 'errors': form.errors}, status=400)

    return render(request, 'crack/drug_list.html', {
        'drugs': drugs,
        'query': query
    })

@role_required('MANAGER')
def bulk_add_drug(request):
    if not request.user.is_manager() and not request.user.is_superuser:
        return render(request, 'crack/forbidden.html')
    
    if request.method == 'POST':
        raw_data = request.POST.get('bulk_data')
        lines = raw_data.strip().split("\n")

        created = 0

        for line in lines:
            try:
                name, wholesale, retail, inventory = [x.strip() for x in line.split(",")]

                Drug.objects.create(
                    name=name,
                    wholesale_price=float(wholesale),
                    retail_price=float(retail),
                    inventory=int(inventory)
                )
                created +=1
            except:
                continue

        return render(request, 'crack/bulk_add_drug.html', {'success':created})
    return render(request, 'crack/bulk_add_drug.html')


@role_required('MANAGER')
@require_POST
def delete_drug(request):
    if not request.user.is_manager() and not request.user.is_superuser:
        return JsonResponse({'success':False}, status=403)
    
    drug_id = request.POST.get('drug_id')
    drug = get_object_or_404(Drug, id=drug_id)
    drug.delete()
    return JsonResponse({'success':True})
    

def drug_list_2(request):
    drugs = Drug.objects.all().order_by('name')
    
    return render(request, 'crack/drug_list_2.html', {
        'drugs':drugs
    })


@role_required('WHOLESALER', 'MANAGER')
def wholesaler_dashboard(request):
    query = request.GET.get('q', '')
    drugs = Drug.objects.filter(inventory__gt=0).order_by('name')
    if query:
        drugs = drugs.filter(name__icontains=query)

    if request.method == 'POST':
        # Read customer info first
        name = request.POST.get("customer_name")
        phone = request.POST.get("customer_number")  # matches HTML

        # Customer optional: allow sale even if blank
        customer = None
        if name or phone:
            customer, created = Customer.objects.get_or_create(
                number=phone,  # your model field
                name=name
            )

        selected_ids = request.POST.getlist('drug_ids')
        if not selected_ids:
            messages.error(request, "Please select at least one drug.")
            return redirect('crack:wholesaler')
        

        with transaction.atomic():
            total = 0
            # Create sale once
            sale = Sale.objects.create(
                seller=request.user,
                customer=customer,
                total_amount=0
            )

            for drug_id in selected_ids:
                drug = Drug.objects.select_for_update().get(id=drug_id)
                qty_raw = request.POST.get(f"qty_{drug_id}", "").strip()

                if not qty_raw:
                    continue
                try:
                    qty = int(qty_raw)
                except ValueError:
                    continue
                if qty <= 0 or qty > drug.inventory:
                    messages.error(request, "Not enough drugs in stock")
                    return redirect('crack:wholesaler')

                subtotal = drug.wholesale_price * qty
                SaleItem.objects.create(
                    sale=sale,
                    drug=drug,
                    quantity=qty,
                    price_at_sale=drug.wholesale_price
                )
                total += subtotal
                
                drug.save()

            sale.total_amount = total
            sale.save()
            return redirect('crack:receipt', sale_id=sale.id)


        messages.success(request, f"Sale completed successfully!")
        return redirect('crack:wholesaler')  # prevents double POST

    return render(request, 'crack/wholesaler_dashboard.html', {
        'drugs': drugs,
        'query': query
    })


@role_required('RETAILER', 'MANAGER')
def retailer_dashboard(request):
    query = request.GET.get('q', '')
    drugs = Drug.objects.filter(inventory__gt=0).order_by('name')

    if query:
        drugs = drugs.filter(name__icontains=query)

    if request.method == 'POST':
        # Read customer info first
        name = request.POST.get("customer_name")
        phone = request.POST.get("customer_number")  # matches your HTML input

        # Customer is optional
        customer = None
        if name or phone:
            customer, created = Customer.objects.get_or_create(
                number=phone,  # actual model field
                name=name
            )

        selected_ids = request.POST.getlist('drug_ids')
        if not selected_ids:
            messages.error(request, "Please select at least one drug.")
            return redirect('crack:retailer')

        with transaction.atomic():
            total = 0
            sale = Sale.objects.create(
                seller=request.user,
                customer=customer,
                total_amount=0
            )

            for drug_id in selected_ids:
                drug = Drug.objects.select_for_update().get(id=drug_id)
                qty_raw = request.POST.get(f"qty_{drug_id}", "").strip()

                if not qty_raw:
                    continue
                try:
                    qty = int(qty_raw)
                except ValueError:
                    continue
                if qty <= 0 or qty > drug.inventory:
                    continue

                subtotal = drug.retail_price * qty
                SaleItem.objects.create(
                    sale=sale,
                    drug=drug,
                    quantity=qty,
                    price_at_sale=drug.retail_price
                )
                total += subtotal

                # Deduct inventory once
                
                drug.save()

            sale.total_amount = total
            sale.save()
            return redirect('crack:receipt', sale_id=sale.id)

        messages.success(request, "Sale completed successfully!")
        return redirect('crack:retailer')  # prevent double POST

    return render(request, 'crack/retailer_dashboard.html', {
        'drugs': drugs,
        'query': query
    })



def sales_view(request):
    sales = SaleItem.objects.select_related('sale', 'drug', 'sale__seller').all().order_by('-sale__date')

    name = request.GET.get('name')
    seller = request.GET.get('seller')
    date = request.GET.get('date')

    if name:
        sales = sales.filter(drug__name__icontains=name)

    if seller:
        sales = sales.filter(sale__seller__username__icontains=seller)

    if date:
        selected_date = datetime.strptime(date, "%Y-%m-%d").date()
        sales = sales.filter(sale__date__date=selected_date)

    return render(request, 'crack/sales.html', {
        'sales': sales
    })

def receipt_view(request, sale_id):
    sale = get_object_or_404(Sale, id=sale_id)

    items = SaleItem.objects.filter(sale=sale).select_related('drug')

    total = items.aggregate(
        total=Sum(F('quantity') * F('price_at_sale'))
    )['total'] or 0

    return render(request, 'crack/receipt.html', {
        'sale':sale,
        'items':items,
        'total':total
    })
