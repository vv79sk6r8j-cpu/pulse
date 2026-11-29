from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, Section
admin.site.register(User, UserAdmin)
@admin.register(Section)
class SectionAdmin(admin.ModelAdmin):
    list_display = ("title", "key", "enabled", "show_in_navigation", "position")
    list_editable = ("enabled", "show_in_navigation", "position")
