from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from accounts.models import User
from providers.models import ProviderProfile, Category


def user_register(request):
    if request.user.is_authenticated:
        return redirect('home')

    categories = Category.objects.all()

    if request.method == 'POST':
        role = request.POST.get('role', User.Role.CUSTOMER)
        email = request.POST.get('email', '').strip()
        username = request.POST.get('username', '').strip() or email.split('@')[0]
        password = request.POST.get('password')
        first_name = request.POST.get('first_name', '').strip()
        last_name = request.POST.get('last_name', '').strip()
        phone_number = request.POST.get('phone_number', '').strip()

        if User.objects.filter(email=email).exists():
            messages.error(request, "An account with this email address already exists.")
            return render(request, 'accounts/register.html', {'categories': categories})

        if User.objects.filter(username=username).exists():
            messages.error(request, "This username is already taken. Please choose another.")
            return render(request, 'accounts/register.html', {'categories': categories})

        user = User.objects.create_user(
            username=username,
            email=email,
            password=password,
            first_name=first_name,
            last_name=last_name,
            phone_number=phone_number,
            role=role
        )

        # If user registered as Service Provider, create ProviderProfile automatically
        if role == User.Role.PROVIDER:
            business_name = request.POST.get('business_name', f"{user.get_full_name() or user.username}'s Business").strip()
            category_id = request.POST.get('category_id')
            tagline = request.POST.get('tagline', '').strip()
            address = request.POST.get('address', '').strip()
            city = request.POST.get('city', 'Main City').strip()

            category = Category.objects.filter(pk=category_id).first() if category_id else None

            ProviderProfile.objects.create(
                user=user,
                business_name=business_name,
                category=category,
                tagline=tagline,
                address=address,
                city=city,
                phone=phone_number,
                is_approved=True  # Auto-approved for fast onboarding demo
            )

        login(request, user)
        messages.success(request, f"Welcome to BookAm, {user.first_name or user.username}! Your account has been created.")

        if user.is_provider:
            return redirect('provider_dashboard')
        elif user.is_platform_admin:
            return redirect('admin_dashboard')
        return redirect('customer_dashboard')

    return render(request, 'accounts/register.html', {'categories': categories})


def user_login(request):
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        login_input = request.POST.get('login_input', '').strip()
        password = request.POST.get('password')

        # Allow login by username or email
        user_obj = User.objects.filter(email=login_input).first()
        username = user_obj.username if user_obj else login_input

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            messages.success(request, f"Welcome back, {user.first_name or user.username}!")
            next_url = request.GET.get('next')
            if next_url:
                return redirect(next_url)
            if user.is_provider:
                return redirect('provider_dashboard')
            elif user.is_platform_admin:
                return redirect('admin_dashboard')
            return redirect('customer_dashboard')
        else:
            messages.error(request, "Invalid username/email or password. Please try again.")

    return render(request, 'accounts/login.html')


@login_required
def user_logout(request):
    logout(request)
    messages.info(request, "You have been logged out successfully.")
    return redirect('home')
