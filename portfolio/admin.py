from django.contrib import admin

from .models import Inquiry


@admin.register(Inquiry)
class InquiryAdmin(admin.ModelAdmin):
    list_display = ("name", "email", "created_on")
    search_fields = ("name", "email", "message")
    readonly_fields = ("created_on",)
