from django.contrib import admin
from .models import Post, Category , AboutUs

class PostAdmin(admin.ModelAdmin):
    list_display = ('title', 'content')  # use exact field names
    search_fields = ('title', 'content')  # use exact field names
    list_filter = ('category' , 'created_at')


# This line is what connects your model to the Django admin panel.
admin.site.register(Post, PostAdmin)
admin.site.register(Category)
admin.site.register(AboutUs)
