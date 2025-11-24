from django.shortcuts import redirect, render, HttpResponse
from .models import Transaction
from decimal import Decimal
from django.db.models import Q
from datetime import date, timedelta
from django.contrib.auth.hashers import make_password
from django.contrib.auth.models import User
from django.contrib.auth import login, logout, authenticate







def register_view(request):
    if request.method == "GET":
        return render(request, "register.html")
    elif request.method == "POST":
        username = request.POST.get("username", None)
        email = request.POST.get("email", None)
        password = request.POST.get("password", None)
        confirm = request.POST.get("confirm_password", None)

        if not username or not email or not password:
            return render(request, "register.html", context={
                "username": username,
                "email": email,
                "error": "All fields are required!"
            })

        if password != confirm:
            return render(request, "register.html", context={
                "username": username,
                "email": email,
                "error": "Password do not match!"
            })

        hash_password = make_password(password)
        user = User(username=username, email=email, password=hash_password)
        user.save()
        return redirect("/login/")








def login_view(request):
    if request.method == "GET":
        return render(request, "login.html")
    elif request.method == "POST":
        username = request.POST.get("username", None)
        password = request.POST.get("password", None)

        if not username or not password:
            return render(request, "login.html", context={
                "username": username,
                "error": "All fields are required!"
            })

        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user=user)
            return redirect("/transactions/")
        return render(request, "login.html", context={
            "username": username,
            "error": "Invalid credentials!"
        })







def logout_view(request):
    try:
        logout(request)
    except Exception as err:
        return HttpResponse(str(err))
    return redirect("/login/")







def transactions_list_create(request):
    if not request.user.is_authenticated:
        return redirect("/login/")

    if request.method == "GET":
        transactions = Transaction.objects.filter(user=request.user)
        print('Hello')
        q = request.GET.get("search", None)
        if q:
            transactions = transactions.filter(description__icontains=q)
        from_amount = request.GET.get("from_amount", None)
        to_amount = request.GET.get("to_amount", None)
        if from_amount and to_amount:
            print('YES')
            transactions = transactions.filter(amount__gte=from_amount, amount__lte=to_amount)
        if from_amount and not to_amount:
            transactions = transactions.filter(amount__gte=from_amount)
        if not from_amount and to_amount:
            transactions = transactions.filter(amount__lte=to_amount)
        
        today = date.today()

        d = request.GET.get("today", None)
        if d:
            transactions = transactions.filter(date=today)


        return render(request, 'transactions_list.html', context={'trxs':transactions})
    


    elif request.method == "POST":
        try:
            amount = Decimal(request.POST.get("amount"))
        except:
            amount = Decimal("0.00")

        trx_type = request.POST.get("type")
        category = request.POST.get("category")
        description = request.POST.get("description")

        Transaction.objects.create(
            user=request.user,
            amount=amount,
            type=trx_type,
            category=category,
            description=description
        )
        return redirect("/transactions/")







def transaction_detail(request, pk):
    if not request.user.is_authenticated:
        return redirect("/login/")

    trx = Transaction.objects.filter(id=pk, user=request.user).first()
    if not trx:
        return HttpResponse("404 not found transaction with this id")
    return render(request, "transaction_detail.html", context={"trx": trx})







def transaction_update(request, pk):
    if not request.user.is_authenticated:
        return redirect("/login/")

    trx = Transaction.objects.filter(id=pk, user=request.user).first()
    if not trx:
        return HttpResponse("404 not found transaction with this id")

    if request.method == "POST":
        try:
            trx.amount = Decimal(request.POST.get("amount"))
        except:
            trx.amount = Decimal("0.00")

        trx.type = request.POST.get("type")
        trx.category = request.POST.get("category")
        trx.description = request.POST.get("description")
        trx.save()

        return redirect(f"/transactions/{trx.id}/")

    return render(request, "transaction_update.html", context={"trx": trx})







def transaction_delete(request, pk):
    if not request.user.is_authenticated:
        return redirect("/login/")

    trx = Transaction.objects.filter(id=pk, user=request.user).first()
    if not trx:
        return HttpResponse("404 not found transaction with this id")

    try:
        return render(request, "transaction_delete_confirm.html", context={
            "reply": "Do you really want delete this transaction?",
            "trx": trx
        })
    except Exception as err:
        return HttpResponse(str(err))




def transaction_delete_confirm(request, pk):
    if not request.user.is_authenticated:
        return redirect("/login/")

    trx = Transaction.objects.filter(id=pk, user=request.user).first()
    if trx:
        trx.delete()

    return redirect("/transactions/")






def summary_view(request):
    if not request.user.is_authenticated:
        return redirect("/login/")

    trxs = Transaction.objects.filter(user=request.user)
    total_income = Decimal("0.00")
    total_expense = Decimal("0.00")

    for t in trxs:
        try:
            amt = Decimal(t.amount)
        except:
            amt = Decimal("0.00")

        if t.type == "income":
            total_income += amt
        elif t.type == "expense":
            total_expense += amt

    balance = total_income - total_expense
    return render(request, "summary.html", context={
        "total_income": total_income,
        "total_expense": total_expense,
        "balance": balance
    })

