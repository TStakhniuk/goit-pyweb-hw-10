from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .forms import RegisterForm, LoginForm

# Create your views here.
def signupuser(request):
    if request.user.is_authenticated:
        return redirect('quotesapp:main')

    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('quotesapp:main')
        return render(request, 'users/signup.html', {"form": form})

    return render(request, 'users/signup.html', {"form": RegisterForm()})


def loginuser(request):
    if request.user.is_authenticated:
        return redirect('quotesapp:main')

    if request.method == 'POST':
        user = authenticate(username=request.POST['username'], password=request.POST['password'])
        if user is None:
            messages.error(request, "Username or password didn’t match!")
            return redirect('users:login')
        login(request, user)
        return redirect('quotesapp:main')

    return render(request, 'users/login.html', {"form": LoginForm()})


@login_required
def logoutuser(request):
    logout(request)
    return redirect('quotesapp:main')