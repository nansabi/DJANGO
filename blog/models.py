from django.db import models
from django.utils.text import slugify
from django.contrib.auth.models import User  # Imports Django’s built-in User model, so we can link posts to users.



# Category
class Category(models.Model):
    name = models.CharField(max_length=100)
    
    def __str__(self):
        return self.name
    
    
    
# Create your models here.
class Post(models.Model):
    title = models.CharField(max_length=100)
    content = models.TextField()
    image_url = models.URLField(null=True)# BLAN=TRUE=> MEANS THIS COLOUMN IS AN OPTIONAL ONE
    created_at = models.DateTimeField(auto_now_add=True)
    slug = models.SlugField(unique=True, null=True,blank=True )
    category = models.ForeignKey(Category , on_delete=models.CASCADE)# FOREIGNKEY=> CREATES A MANY TO ONE RELATION ONDELETE = > IF A CATEGORY IS DELETED AND ALL THE POSTS UNDER IT ALSO GETS DELETED
    user = models.ForeignKey(User ,  on_delete=models.CASCADE , null=True)
    
    def save(self, *args, **kwargs):
        self.slug = slugify(self.title)
        # Automatically converts title into a slug (e.g., "My First Post" -> "my-first-post")
        super().save(*args, **kwargs)
    
    
    def __str__(self):# THIS SHOWS THE TITLE NAME INSTAED OF SHOWING THE CONFUSING OBJECTS NAMES
        return self.title
    
class AboutUs(models.Model):
    content = models.TextField()
    