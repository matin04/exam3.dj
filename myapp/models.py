from django.db import models
from django.contrib.auth.models import AbstractUser



class User(AbstractUser):
    def __str__(self):
        return self.username


class Category(models.Model):
    name = models.CharField( max_length=100)
    
    def __str__(self):
        return self.name


class Curs(models.Model):
    title = models.CharField(max_length=150)
    description = models.TextField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    category = models.ForeignKey(Category, on_delete=models.CASCADE)
    image = models.ImageField(upload_to='image/',blank=True)
    video = models.FileField(upload_to='video/', blank=True)
    create_at = models.DateTimeField( auto_now_add=True)
    
    def __str__(self):
        return self.title

class Module(models.Model):
    description = models.TextField()
    video = models.FileField( upload_to='video/', blank=True)
    course = models.ForeignKey(Curs, on_delete=models.CASCADE)
    
    def __str__(self):
        return self.description

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    avatar = models.ImageField(upload_to='image/', blank=True)
    
    def __str__(self):
        return self.user.username
    
class Comment(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    course = models.ForeignKey(Curs, on_delete=models.CASCADE, null=True, blank=True)
    module = models.ForeignKey(Module, on_delete=models.CASCADE, null=True, blank=True)
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        target = self.course.title if self.course else f"Module {self.module.id}"
        return f"{self.user.username} on {target}: {self.text[:30]}"
