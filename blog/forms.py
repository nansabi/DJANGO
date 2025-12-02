from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.contrib.auth import authenticate
from blog.models import Category, Post

class ContactForm(forms.Form):
    name = forms.CharField(label='Name', max_length=100, required=True)
    email = forms.EmailField(label='Email', required=True)
    message = forms.CharField(label='Message', required=True)

class RegisterForm(UserCreationForm):# USERCREATIONFORM = > DJANGO BUILT IN FORM WHICH ALREDY HAS USERNAME PASSWORD AND CONFIRM PASS FIELS SO WE JUST ADD OUR EMAIL CUSTOM FIELD EXTRA
    email = forms.EmailField(label="Email", required=True)

    class Meta: # THIS TELLS WHICH DATABASE MODEL THE FORM IS CONNECTED TO AND WHAT ARE THE FIELDS TO APPERR
        model = User  # THIS FORM IS CONNECTED TO THE USER MODEL
        fields = ['username', 'email', 'password1', 'password2'] # show these input boxes in the form
    def clean(self):
        cleaned_data = super().clean() # VALUES STORED IN CLEANED DATA AFTER THR VALIDATION 
        password1 = cleaned_data.get("password1")
        password2 = cleaned_data.get("password2")

        if password1 and password2 and password1 != password2:
            self.add_error("password2", "Passwords do not match!")

        return cleaned_data

# AFTER THE BASIC FIELD LEVEL VALIDATION IT CONTAINS LIKE THIS
# cleaned_data = {
#     'username': 'john',
#     'email': 'john@example.com',
#     'password1': 'abc123',
#     'password2': 'abc123'
# }


class LoginForm(forms.Form):
   username =  forms.CharField(label='username',max_length=100 , required=True)
   password =  forms.CharField(label='password',max_length=100 , required=True)
   
   def clean(self): # CLEAN() => IT IS THE SPECIAL METHOS CALLED IN DJANGO AFTER INDIVIDUAL FIELD CHECK
       cleaned_data = super().clean()
       username = cleaned_data.get("username")
       password = cleaned_data.get("password")
       if username and password: # Only try to authenticate when both fields are present
           user = authenticate(username = username , password = password) # Checks the username + password against the user database
           if user is None: # IF NO MATCHING USER
               raise forms.ValidationError("Invalid username and password !")
           
class ForgotPasswordForm(forms.Form):
    email = forms.EmailField(label='Email', max_length=250, required=True)

    def clean(self):
        cleaned_data = super().clean()
        email = cleaned_data.get('email')

        if not User.objects.filter(email=email).exists(): # CHECKS THE DATABASE ARE THERE ANY  USERS EXISTS IF EXISTS THEN TRUE ELSE FALSE
            raise forms.ValidationError("Not Registered Yet!")
        return cleaned_data # this is required so form.is_valid() can succeed
    
class ResetPasswordForm(forms.Form):
    new_password = forms.CharField(label='New Password', min_length=8)
    confirm_password = forms.CharField(label='Confirm Password', min_length=8)

    def clean(self):
        cleaned_data = super().clean()
        new_password = cleaned_data.get("new_password")
        confirm_password = cleaned_data.get("confirm_password")

        if new_password and confirm_password and new_password != confirm_password:
            self.add_error("confirm_password", "Passwords do not match!")

        return cleaned_data
class PostForm(forms.ModelForm):
    title = forms.CharField(label='Title' , max_length=200 , required=True)
    content = forms.CharField(label='Content' , required=True)
    category = forms.ModelChoiceField(label='Category' , required=True , queryset=Category.objects.all())
    
    class Meta:
        model = Post
        fields = ['title' , 'content' , 'category']
        
    def clean(self):
        cleaned_data = super().clean()
        title = cleaned_data.get('title')
        content = cleaned_data.get('content')

        if title and len(title)<5:
            raise forms.ValidationError(' Your title must be atleast 5 char')
        if content and len(content)<10:
            raise forms.ValidationError('Your content must be atleast 10 char')
        return cleaned_data
