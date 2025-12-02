from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse, Http404
from django.urls import reverse
import logging

from .models import Category, Post, AboutUs
from django.core.paginator import Paginator

from .forms import ContactForm, ForgotPasswordForm, PostForm, RegisterForm, LoginForm, ResetPasswordForm
from django.contrib import messages
from django.contrib.auth import authenticate, login as auth_login
from django.contrib.auth import logout as auth_logout
from django.contrib.auth.models import User
from django.contrib.auth.tokens import default_token_generator
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes
from django.contrib.sites.shortcuts import get_current_site
from django.template.loader import render_to_string
from django.core.mail import send_mail
from django.contrib.auth.decorators import login_required


# ------------------------------------------------
# HOME PAGE
# ------------------------------------------------
def index(request):
    blog_title = "Latest Posts"
    all_posts = Post.objects.all()

    paginator = Paginator(all_posts, 5)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, "blog/index.html", {
        'blog_title': blog_title,
        'page_obj': page_obj
    })


# ------------------------------------------------
# POST DETAIL PAGE
# ------------------------------------------------
def detail(request, slug):
    try:
        post = Post.objects.get(slug=slug)
        related_posts = Post.objects.filter(category=post.category).exclude(pk=post.id)
    except Post.DoesNotExist:
        raise Http404("Post Does Not Exists!")

    return render(request, "blog/detail.html", {
        'post': post,
        'related_posts': related_posts
    })


# ------------------------------------------------
# REDIRECTS
# ------------------------------------------------
def old_url_redirect(request):
    return redirect(reverse('blog:new_page_url'))


def new_url_view(request):
    return HttpResponse("This is a new Url")


# ------------------------------------------------
# CONTACT PAGE
# ------------------------------------------------
def contact(request):
    if request.method == 'POST':
        form = ContactForm(request.POST)

        name = request.POST.get('name')
        email = request.POST.get('email')
        message = request.POST.get('message')

        logger = logging.getLogger("TESTING")

        if form.is_valid():
            logger.debug(f"POST_Data is {form.cleaned_data['name']} {form.cleaned_data['email']} {form.cleaned_data['message']}")
            success_message = 'Your Email has been sent !'
            return render(request, "blog/contact.html", {'form': form, 'success_message': success_message})
        else:
            logger.debug("Form Validation Failure")
            return render(request, "blog/contact.html", {'form': form, 'name': name, 'email': email, 'message': message})

    return render(request, "blog/contact.html")


# ------------------------------------------------
# ABOUT PAGE
# ------------------------------------------------
def about(request):
    about_row = AboutUs.objects.first()
    if about_row is None or not about_row.content:
        about_content = "Default content runs here"
    else:
        about_content = about_row.content

    return render(request, "blog/about.html", {'about_content': about_content})


# ------------------------------------------------
# REGISTER
# ------------------------------------------------
def register(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)

        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password1'])
            user.save()
            messages.success(request, 'Registration Successfull , Now You can login ')
            return redirect("blog:login")
    else:
        form = RegisterForm()

    return render(request, "blog/register.html", {"form": form})


# ------------------------------------------------
# LOGIN
# ------------------------------------------------
def login(request):
    if request.method == 'POST':
        form = LoginForm(request.POST)

        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']

            user = authenticate(username=username, password=password)

            if user is not None:
                auth_login(request, user)
                messages.success(request, f"Welcome {username}!")
                return redirect("blog:dashboard")
            else:
                form.add_error(None, "Invalid username or password")

    else:
        form = LoginForm()

    return render(request, "blog/login.html", {'form': form})


# ------------------------------------------------
# DASHBOARD
# ------------------------------------------------
@login_required
def dashboard(request):
    blog_title = "My Posts"
    all_posts = Post.objects.filter(user=request.user)

    paginator = Paginator(all_posts, 5)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, "blog/dashboard.html", {
        "blog_title": blog_title,
        'page_obj': page_obj
    })


# ------------------------------------------------
# LOGOUT
# ------------------------------------------------
def logout(request):
    auth_logout(request)
    return redirect("blog:index")


# ------------------------------------------------
# FORGOT PASSWORD
# ------------------------------------------------
def forgot_password(request):
    form = ForgotPasswordForm()

    if request.method == 'POST':
        form = ForgotPasswordForm(request.POST)

        if form.is_valid():
            email = form.cleaned_data['email']

            try:
                user = User.objects.get(email=email)
            except User.DoesNotExist:
                messages.error(request, "Email not found!")
                return render(request, "blog/forgot_password.html", {'form': form})

            token = default_token_generator.make_token(user)
            uid = urlsafe_base64_encode(force_bytes(user.pk))

            current_site = get_current_site(request)
            domain = current_site.domain

            subject = "Reset Password Requested"
            message = render_to_string(
                'blog/reset_password_email.html',
                {'domain': domain, 'uid': uid, 'token': token}
            )

            send_mail(subject, message, 'noreply@abi.com', [email])

            messages.success(request, "Email has been Sent")
            return redirect("blog:forgot_password")

    return render(request, "blog/forgot_password.html", {'form': form})


# ------------------------------------------------
# RESET PASSWORD
# ------------------------------------------------
def reset_password(request, uidb64, token):
    form = ResetPasswordForm()

    try:
        uid = urlsafe_base64_decode(uidb64).decode()
        user = User.objects.get(pk=uid)
    except:
        user = None

    if user is not None and default_token_generator.check_token(user, token):
        if request.method == 'POST':
            form = ResetPasswordForm(request.POST)
            if form.is_valid():
                new_password = form.cleaned_data['new_password']
                user.set_password(new_password)
                user.save()
                messages.success(request, "Your password has been reset successfully!")
                return redirect("blog:login")

        return render(request, "blog/reset_password.html", {'form': form})

    else:
        messages.error(request, "Invalid or expired password reset link.")
        return redirect("blog:forgot_password")


# ------------------------------------------------
# NEW POST (ImageField)
# ------------------------------------------------
@login_required
def new_post(request):
    categories = Category.objects.all()
    post = None

    if request.method == 'POST':
        title = request.POST.get('title')
        content = request.POST.get('content')
        category_id = request.POST.get('category')
        image = request.FILES.get('image')

        if title and content and category_id:
            category = Category.objects.get(id=category_id)
            post = Post.objects.create(
                title=title,
                content=content,
                category=category,
                user=request.user,
                image=image
            )
            return redirect('blog:dashboard')

    return render(request, 'blog/new_post.html', {
        'categories': categories,
        'post': post,
        'form': request.POST
    })


# ------------------------------------------------
# EDIT POST
# ------------------------------------------------
@login_required
def edit_post(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    categories = Category.objects.all()

    if request.method == 'POST':
        post.title = request.POST.get('title')
        post.content = request.POST.get('content')
        post.category = get_object_or_404(Category, id=request.POST.get('category'))

        if request.FILES.get('image'):
            post.image = request.FILES['image']

        post.save()
        return redirect('blog:dashboard')

    return render(request, 'blog/edit_post.html', {
        'post': post,
        'categories': categories
    })
    
# -------------------------
# DELETE POST
# -------------------------
@login_required
def delete_post(request, post_id):
    post = get_object_or_404(Post, id=post_id, user=request.user)

    if request.method == 'POST':
        post.delete()
        messages.success(request, "Post deleted successfully!")
        return redirect('blog:dashboard')

    return render(request, 'blog/confirm_delete.html', {'post': post})

