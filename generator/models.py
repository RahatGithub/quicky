from django.db import models



class AttributeType(models.Model):
    display_name = models.CharField(max_length=150)
    name = models.CharField(max_length=100, unique=True)
    data_type = models.CharField(max_length=100)
    options = models.JSONField(blank=True, null=True)
    description = models.TextField(blank=True, null=True)

    def __str__(self):
        # return f"{self.display_name}, Desc: {self.description}"
        return self.display_name



class Attribute(models.Model):
    RELATED_TO_CHOICES = [
        ('person', 'Person'),
        ('object', 'Object'),
        ('place', 'Place'),
        ('event', 'Event'),
        ('post', 'Post'),
        ('common', 'Common/Miscellaneous'),
    ]
    display_name = models.CharField(max_length=150)
    name = models.CharField(max_length=100, unique=True)
    attribute_type = models.ForeignKey(AttributeType, on_delete=models.CASCADE)
    related_to = models.CharField(max_length=20, choices=RELATED_TO_CHOICES, default='common')

    def __str__(self):
        return self.display_name