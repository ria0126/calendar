from django.urls import path
from .views import (
    StudyRecordCreateView, 
    StudyRecordDeleteView, 
    StudyRecordUpdateView, 
    StudyCalendarView,
    SubjectManageView,
    SubjectDeleteView,
    StudyRecordCSVExportView,
)

app_name = 'records'

urlpatterns = [
    path('', StudyCalendarView.as_view(), name= 'calendar'),
    # path('list/', StudyRecordListView.as_view(), name= 'record_list'),
    path('create/', StudyRecordCreateView.as_view(), name= 'record_create'),
    path('update/<int:pk>/', StudyRecordUpdateView.as_view(), name='record_update'),  
    path('delete/<int:pk>/', StudyRecordDeleteView.as_view(), name='record_delete'),
    path('calendar/<int:year>/<int:month>/', StudyCalendarView.as_view(), name='calendar_move'),
    path('subjects/', SubjectManageView.as_view(), name='subject_manage'),
    path('subjects/delete/<int:pk>/', SubjectDeleteView.as_view(), name='subject_delete'),
    path('calendar/<int:year>/<int:month>/csv/', StudyRecordCSVExportView.as_view(), name='csv_export'),
]
