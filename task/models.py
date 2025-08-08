from django.db import models
from django.utils import timezone
from user.models import User


class Task(models.Model):
	id = models.AutoField(primary_key=True, editable=False)
	name = models.CharField(max_length=100, null=False, blank=False)
	description = models.CharField(max_length=250, null=True, blank=True)
	user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='task')
	due_date = models.DateTimeField(default=timezone.now)
	created_at = models.DateTimeField(auto_now_add=True)
