from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver

from .models import Post
from .services.semantic_search import (
    index_post,
    delete_post_from_index,
)


@receiver(post_save, sender=Post)
def index_blog(sender, instance, **kwargs):
    index_post(instance)


@receiver(post_delete, sender=Post)
def remove_blog(sender, instance, **kwargs):
    delete_post_from_index(instance.id)