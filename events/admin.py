from django.contrib import admin

# Register your models here.
from .models import Event, Registration

class EventAdmin(admin.ModelAdmin):
    list_display = ('title', 'date', 'organizer')
    list_filter = ('date', 'organizer')
    search_fields = ('title', 'organizer__username')
    
admin.site.register(Event, EventAdmin)
admin.site.register(Registration)