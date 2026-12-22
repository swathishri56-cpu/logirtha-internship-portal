from django.contrib import admin
from .models import Student

@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'email', 'college', 'domain', 'duration_days', 'status')
    list_filter = ('status', 'domain', 'mode')
    search_fields = ('full_name', 'email', 'roll_number')
    list_editable = ('status',)
    actions = ['approve_selected', 'mark_pending']

    @admin.action(description="Approve selected interns")
    def approve_selected(self, request, queryset):
        queryset.update(status='Approved')

    @admin.action(description="Set selected interns to Pending")
    def mark_pending(self, request, queryset):
        queryset.update(status='Pending')