from django.contrib import admin
from .models import Student  # Change 'Student' if your model has a different name

@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'email', 'college_name', 'domain', 'duration', 'status')
    list_filter = ('status', 'domain', 'mode')
    search_fields = ('full_name', 'email', 'roll_number')
    list_editable = ('status',)  # Lets you change Pending -> Approved right in the table
    actions = ['approve_selected', 'mark_pending']

    @admin.action(description="Approve selected interns")
    def approve_selected(self, request, queryset):
        queryset.update(status='Approved')

    @admin.action(description="Set selected interns to Pending")
    def mark_pending(self, request, queryset):
        queryset.update(status='Pending')