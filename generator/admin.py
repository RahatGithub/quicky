from django.contrib import admin
from .models import AttributeType, Attribute

@admin.register(AttributeType)
class AttributeTypeAdmin(admin.ModelAdmin):
    list_display = ('display_name', 'name', 'data_type')
    list_filter = ('name', 'display_name', 'data_type')
    search_fields = ('name', 'display_name')


@admin.register(Attribute)
class AttributeAdmin(admin.ModelAdmin):
    list_display = ('display_name', 'name', 'related_to', 'attribute_type')
    list_filter = ('related_to', 'attribute_type')
    search_fields = ('name', 'display_name')