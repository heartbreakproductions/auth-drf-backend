from django.db import models
from django.contrib.auth.models import User
from django.utils.text import slugify


def generate_unique_slug(instance):
    base_slug = slugify(instance.title)
    slug = base_slug
    counter = 1

    while Post.objects.filter(slug=slug).exists():
        slug = f"{base_slug}-{counter}"
        counter += 1

    return slug


class Post(models.Model):
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True, blank=True)
    body = models.TextField()
    image = models.ImageField(upload_to='posts/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

    # ⭐ automatically update slug on title change
    def save(self, *args, **kwargs):
        if self.pk:
            old = Post.objects.filter(pk=self.pk).first()
            if old and old.title != self.title:
                # title changed → generate a new slug
                self.slug = generate_unique_slug(self)
        else:
            # new post → initial slug
            if not self.slug:
                self.slug = generate_unique_slug(self)

        super().save(*args, **kwargs)


class Comment(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name="comments")
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    body = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.author.username}: {self.body[:20]}"

