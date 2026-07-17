from django.shortcuts import render, redirect
from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from django.contrib.auth.mixins import LoginRequiredMixin
from .models import StudyRecord, Subject, Goal
from django.urls import reverse_lazy
from .forms import StudyRecordForm, SubjectForm, GoalForm
from collections import defaultdict
import csv
from django.http import HttpResponse
from django.views import View


class StudyRecordUpdateView(LoginRequiredMixin, UpdateView):
    model = StudyRecord
    form_class = StudyRecordForm
    template_name = 'records/record_form.html'  # 新規登録と同じHTMLを使い回せます！
    success_url = reverse_lazy('records:calendar')

    def get_queryset(self):
        # 他人の記録を勝手に編集できないように制限する
        return StudyRecord.objects.filter(user=self.request.user)


class StudyRecordDeleteView(LoginRequiredMixin, DeleteView):
    model = StudyRecord
    template_name = 'records/record_confirm_delete.html'  # 削除確認用のHTML
    success_url = reverse_lazy('records:calendar')

    def get_queryset(self):
        # 他人の記録を勝手に削除できないように制限する
        return StudyRecord.objects.filter(user=self.request.user)

    
class StudyRecordCreateView(LoginRequiredMixin, CreateView):
    model = StudyRecord
    form_class = StudyRecordForm
    template_name = 'records/record_form.html'
    success_url = reverse_lazy('records:calendar')  # 保存に成功したらカレンダー画面に戻る

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs

    def get_initial(self):
        initial = super().get_initial()
        
        # URLのパラメータ（?date=YYYY-MM-DD）を取得
        date_str = self.request.GET.get('date')
        start_str = self.request.GET.get('start')
        end_str = self.request.GET.get('end')
        
        if date_str:
            initial['date'] = date_str
        if start_str:
            initial['start_time'] = start_str
        if end_str:
            initial['end_time'] = end_str
            
        return initial


    def form_valid(self, form):
        # 現在ログインしているユーザーを、作成するレコードのuserフィールドに自動でセットする
        form.instance.user = self.request.user
        return super().form_valid(form)

# 5. 科目の一覧表示 ＆ 新規追加画面    
class SubjectManageView(LoginRequiredMixin, CreateView):
    model = Subject
    form_class = SubjectForm
    template_name = 'records/subject_manage.html'
    success_url = reverse_lazy('records:subject_manage') # 登録後、同じ画面をリロード

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # ログインユーザーが登録した科目一覧をテンプレートに渡す
        context['subjects'] = Subject.objects.filter(user=self.request.user)
        return context

    def form_valid(self, form):
        form.instance.user = self.request.user
        return super().form_valid(form)
    
# 6. 科目の削除
class SubjectDeleteView(LoginRequiredMixin, DeleteView):
    model = Subject
    template_name = 'records/subject_confirm_delete.html'
    success_url = reverse_lazy('records:subject_manage') # 削除後、科目管理画面に戻る

    def get_queryset(self):
        return Subject.objects.filter(user=self.request.user)
    



    
#カレンダーで追加
import calendar
from datetime import date, datetime, timedelta
from django.views.generic import TemplateView

class StudyCalendarView(LoginRequiredMixin, TemplateView):
    template_name = 'records/calendar.html'

    def post(self, request, *args, **kwargs):
        # すでに目標がある場合は更新、なければ新規作成
        goal, created = Goal.objects.get_or_create(user=request.user, defaults={'title': '', 'deadline': date.today()})
        form = GoalForm(request.POST, instance=goal)
        if form.is_valid():
            form.save()
        # 保存したら同じカレンダー画面にリダイレクト
        return redirect(request.path)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # 1. 表示する年月を取得（URLから取得、なければ現在の年月）
        year = self.kwargs.get('year', datetime.now().year)
        month = self.kwargs.get('month', datetime.now().month)
        
        # 2. 前月・翌月の年月を計算（カレンダー切り替え用）
        current_month_first_day = date(year, month, 1)
        prev_month_last_day = current_month_first_day - timedelta(days=1)
        next_month_first_day = (current_month_first_day + timedelta(days=32)).replace(day=1)
        
        # カレンダーを「日曜日始まり」に設定する
        calendar.setfirstweekday(6) # 6は日曜日
        # 週ごとの日付リストを取得
        month_calendar = calendar.monthcalendar(year, month)

        # 4. ログインユーザーの今月の勉強記録をすべて取得
        records = StudyRecord.objects.filter(
            user=self.request.user,
            date__year=year,
            date__month=month
        )
        
        # 5. 日付ごとに記録を分類する辞書を作成
        # 例: {1: [record1, record2], 15: [record3]}
        records_by_day = {}
        for r in records:
            day = r.date.day
            if day not in records_by_day:
                records_by_day[day] = []
            records_by_day[day].append(r)

        #円グラフ
        subject_totals = defaultdict(int)
        for r in records:
            if r.subject:
                subject_totals[r.subject.name] += r.study_duration()

        total_chart_minutes = sum(subject_totals.values())

        chart_data = []
        for name, minutes in subject_totals.items():
            percent = round(minutes / total_chart_minutes * 100, 1) if total_chart_minutes > 0 else 0
            chart_data.append({
                'name': name,
                'minutes': minutes,
                'percent':percent,
            })
        context['chart_labels'] = [d['name'] for d in chart_data]
        context['chart_values'] = [d['percent'] for d in chart_data]   # ← 割合をグラフに渡す
        context['chart_minutes'] = [d['minutes'] for d in chart_data]  # ← 分数もツールチップ用に渡す
        context['total_chart_minutes'] = total_chart_minutes        
            
        # 6. テンプレートに渡すデータをセット
        context['year'] = year
        context['month'] = month
        context['prev_month'] = prev_month_last_day
        context['next_month'] = next_month_first_day
        context['month_calendar'] = month_calendar
        context['records_by_day'] = records_by_day
        context['today']= date.today()

        # ↓↓↓ ここから追加：今月の合計勉強時間の計算 ↓↓↓
        total_minutes = 0
        for r in records:
            total_minutes += r.study_duration()  # 各記録の分数を足していく
            
        # 分を「時間と分」に変換（例: 130分 -> 2時間10分）
        total_hours = total_minutes // 60
        remaining_minutes = total_minutes % 60
        
        # テンプレートで使いやすいように辞書にしてcontextに渡す
        context['total_study_time'] = {
            'hours': total_hours,
            'minutes': remaining_minutes,
            'has_time': total_minutes > 0  # 勉強時間が1分以上あるかどうかのフラグ
        }

        try:
            goal = Goal.objects.get(user=self.request.user)
            context['goal'] =goal
            context['goal_form'] = GoalForm(instance=goal)
        except Goal.DoesNotExist:
            context['goal'] = None
            context['goal_form'] = GoalForm()
        return context
    
class StudyRecordCSVExportView(LoginRequiredMixin, View):
    def get(self, request, year, month, *args, **kwargs):
        # 1. 指定された年月のログインユーザーのデータを取得
        records = StudyRecord.objects.filter(
            user=request.user,
            date__year=year,
            date__month=month
        ).order_by('date', 'start_time')

        # 2. レスポンスの設定（CSVファイルとしてダウンロードさせるための設定）
        response = HttpResponse(content_type='text/csv; charset=utf-8-sig') # Excelで文字化けしないように utf-8-sig にする
        filename = f"study_record_{year}_{month:02d}.csv"
        response['Content-Disposition'] = f'attachment; filename="{filename}"'

        # 3. CSVライターの作成
        writer = csv.writer(response)
        
        # ヘッダー（1行目）を書き込む
        writer.writerow(['学習日', '科目名', '開始時刻', '終了時刻', '学習時間(分)'])

        # 4. データを1行ずつ書き込む
        for r in records:
            subject_name = r.subject.name if r.subject else '未分類'
            writer.writerow([
                r.date.strftime('%Y-%m-%d'),
                subject_name,
                r.start_time.strftime('%H:%M'),
                r.end_time.strftime('%H:%M'),
                r.study_duration(),
            ])

        return response