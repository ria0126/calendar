from django.contrib import admin
from.models import StudyRecord

# Register your models here.
@admin.register(StudyRecord)
class StudyRecordAdmin(admin.ModelAdmin):
    list_display = ['date','subject', 'start_time', 'end_time', 'user']
    list_filter = ['date', 'user']
    search_fields = ['subject', 'content']