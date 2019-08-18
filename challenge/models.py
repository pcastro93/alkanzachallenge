from django.db import models

class Result(models.Model):
  autoId = models.AutoField(primary_key=True)
  minimum = models.IntegerField()
  radius = models.IntegerField()
  longitude = models.DecimalField(max_digits=10, decimal_places=7)
  latitude = models.DecimalField(max_digits=10, decimal_places=7)
  dateTime = models.DateTimeField(auto_now_add=True)

