from django.db.models.signals import post_migrate
from django.contrib.auth.models import Group, Permission
from django.dispatch import receiver
from django.contrib.contenttypes.models import ContentType
from .models import Post

@receiver(post_migrate)
def create_default_groups(sender, **kwargs):
    if sender.name == 'blog':
        # Create Author group
        author_group, created = Group.objects.get_or_create(name='Author')

        # Add permissions to Author group
        post_ct = ContentType.objects.get_for_model(Post)
        perms = ['add_post', 'change_post', 'delete_post']
        for perm_name in perms:
            perm = Permission.objects.get(codename=perm_name, content_type=post_ct)
            author_group.permissions.add(perm)
