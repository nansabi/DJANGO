from django.shortcuts import render,redirect # YOUR USING THE PYTHON'S RENDER FUNCTION IT IS USED TO SHOW THE HTML TEMPLATES
from django.http import HttpResponse # THIS GIVES YOU THE ACCESS TO THE HTML RESPONSE IT IS  USED TO SEND PLAIN TEXT BACK TO THE BROWSER
from django.urls import reverse
import logging
from .models import Category, Post, AboutUs #“Go to models.py and bring the Post class here so we can use it.”
from django.http import Http404
from django.core.paginator import Paginator
from .forms import ContactForm, ForgotPasswordForm, PostForm , RegisterForm , LoginForm, ResetPasswordForm
from django.contrib import messages
from django.contrib.auth import authenticate,login as auth_login
from django.contrib.auth import logout as auth_logout
from django.contrib.auth.models import User
from django.contrib.auth.tokens import default_token_generator
from django.utils.http import urlsafe_base64_encode , urlsafe_base64_decode
from django.utils.encoding import force_bytes
from django.contrib.sites.shortcuts import get_current_site
from django.template.loader import render_to_string
from django.core.mail import send_mail


# Create your views here.
# STATIC DEMO DATA

# posts = [
#         {'id': 1,  'title':'Post 1', 'content':'Content of the Post 1'},
#         {'id': 2, 'title':'Post 2', 'content':'Content of the Post 2'},
#         {'id': 3, 'title':'Post 3', 'content':'Content of the Post 3'},
#         {'id': 4, 'title':'Post 4', 'content':'Content of the Post 4'}
#     ]



def index(request):
    
    blog_title = "Latest Posts"
    
    #getting data from post model
    all_posts = posts = Post.objects.all() #“Go to the Post table in the database and bring all the rows.
    
    #return HttpResponse("Hello world , You are at blog's index")
    #PAGINATE
    paginator = Paginator(all_posts , 5)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    # TO RENDER A HTML PAGE 
    return render(request , "blog/index.html",{'blog_title':blog_title , 'page_obj':page_obj})


def detail(request , slug):
   # FOR STATIC DATA PURPOSE ONLY
   # post = next((item for item in posts if item['id'] == post_id),None)
  
  
   # return HttpResponse(f"You are viewing the post detail page . And ID is {post_id}")
   
   
   
    #    logger = logging.getLogger("TESTING")
    #    logger.debug(f'post variable is{post}')
    try:
        #post = Post.objects.get(pk=post_id )
        post = Post.objects.get(slug = slug )
        related_posts = Post.objects.filter(category = post.category).exclude(pk = post.id)
        # GETTING DATA FROM MODEL BY POST ID
        #“Go to the Post table. Find the row whose ID = post_id. Bring that single row.”
        # PK=> PRIMARY KEY IN DJANGO IT MEANS THE ID USUALLY
        # TO RENDER A HTML PAGE 
    except Post.DoesNotExist:
       raise Http404("Post Does Not Exists!")
   
   
    return render(request , "blog/detail.html", {'post': post ,'related_posts':related_posts})


# REDIRECTS
def old_url_redirect(request):
    #return redirect("new_url")
    
    # reverse function
    return redirect(reverse('blog:new_page_url'))
def new_url_view(request):
    return HttpResponse("This is a new Url")


def contact(request):
    if request.method == 'POST':#If the user clicked Submit button → it is POST
      form =  ContactForm( request.POST)# IT  collects the typed data from the form
      name = request.POST.get('name')
      email = request.POST.get('email')
      message = request.POST.get('message')
      logger = logging.getLogger("TESTING")
      if form.is_valid():
        logger.debug(f'POST_Data is{form.cleaned_data['name']} {form.cleaned_data['email']} {form.cleaned_data['message']}')
        success_message = 'Your Email has been sent !'
        return render(request, "blog/contact.html" , {'form':form , 'success_message': success_message})

      else:
        logger.debug("Form Validation Failure")
      return render(request, "blog/contact.html" , {'form':form , 'name':name , 'email':email , 'message':message})
    return render(request, "blog/contact.html")
        
def about(request):
  about_content = AboutUs.objects.first()# grabs the first row from the AboutUs table.  .content=> gets the text you typed in admin.
  if about_content is None or not about_content.content:
    about_content = "Default content runs here" # DEFAULT TEXT
  else:
    about_content = about_content.content
  return render(request, "blog/about.html" , {'about_content':about_content})

def register(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)   # Receive submitted data AND PREVENTS THE RELOADING OF THE PAGE THIS IS USED TO STORE THE OLD VALUES IN THE FORM
        if form.is_valid():
            user = form.save(commit=False)# CREATES A NEW USER INSTANCE BUT DONT SAVE IMMEDIATELY
            user.set_password(form.cleaned_data['password1']) # Converts plain password into encrypted format
            user.save()
            messages.success(request , 'Registration Successfull , Now You can login ')
            return redirect("blog:login") 
    else:
        form = RegisterForm()               # Show empty form

    return render(request, "blog/register.html", {"form": form})

# -------------------
# LOGIN VIEW
# -------------------
def login(request):
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = authenticate(username=username, password=password) # CHECK WHETHER USERNAME+PASSWORD MATCHES IN DATABASE
            if user is not None: #  IF USER EXISTS
                auth_login(request, user)
                messages.success(request, f"Welcome {username}!")
                return redirect("blog:dashboard")  # redirect after successful login
            else:
                form.add_error(None, "Invalid username or password")  # non-field error
    else:
        form = LoginForm()
    
    return render(request, "blog/login.html", {'form': form})
  
def dashboard(request):
  blog_title = "My Posts"
  all_posts = Post.objects.filter(user=request.user)

  
  #paginate
  paginator = Paginator(all_posts , 5)
  page_number = request.GET.get('page')
  page_obj = paginator.get_page(page_number)
  return render(request  ,"blog/dashboard.html" , {"blog_title":blog_title , 'page_obj':page_obj})

def logout(request):
  auth_logout(request) # Remove session and logout user
  return redirect("blog:index")  

def forgot_password(request):
  form = ForgotPasswordForm()
  if request.method == 'POST':# IF USER SUBMITTED THE EMAIL
    form = ForgotPasswordForm(request.POST)# TAKES THE ENTERED EMAIL VALUE
    if form.is_valid():
      email = form.cleaned_data['email']
      user = User.objects.get(email = email) # FIND THE USER USING THE EMAIL
      # send email to reset password 
      token = default_token_generator.make_token(user) # CREATE A SECREAT KEY FOR THE PASSWORD RESET
      uid = urlsafe_base64_encode(force_bytes(user.pk)) # CONVERTS THE USER ID TO SAFE FORMAT FOR URL
      current_site = get_current_site(request) # GET THE WEBSITES NAME AUTOMATICALLY
      domain = current_site.domain # 127.0.0.8000
      subject = "Reset Password Requested"
      message = render_to_string('blog/reset_password_email.html' , {'domain' : domain , 'uid':uid, 'token':token})

      send_mail(subject , message , 'noreply@abi.com' , [email]) # SEND THE EMAIL TO THE USER
      messages.success(request , 'Email has been Sent')
  return render(request  ,"blog/forgot_password.html" , {'form':form})


# RESET PASSWORD
def reset_password(request, uidb64, token): # UID=> ENCODES THE USERID  TOKEN => SECURITY KEY TO VERIFY IF LINK IS REAL OR NOTT EXPIRED
    form = ResetPasswordForm()
# DECODES THE USERID
    try:
        uid = urlsafe_base64_decode(uidb64).decode()# Convert encoded user id back to normal
        user = User.objects.get(pk=uid)# Find that user in database using primary key (id)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        user = None

    if user is not None and default_token_generator.check_token(user, token):
        if request.method == 'POST':
            form = ResetPasswordForm(request.POST)
            if form.is_valid():
                new_password = form.cleaned_data['new_password']
                user.set_password(new_password)
                user.save() # manually save the changes to the database.
                messages.success(request, "Your password has been reset successfully!")
                return redirect("blog:login")

        return render(request, "blog/reset_password.html", {'form': form})

    else:
        messages.error(request, "Invalid or expired password reset link.")
        return redirect("blog:forgot_password")

def new_post(request):
    categories = Category.objects.all()
    form = PostForm()
    if request.method == 'POST':
       form = PostForm(request.POST)
       if form.is_valid():
         post = form.save()
         return redirect('blog:dashboard')
    # GET request (page load)
    return render(request, "blog/new_post.html", {'categories': categories, 'form': form})
