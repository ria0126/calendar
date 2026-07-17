from django.db import models
from django.contrib.auth.models import User
# Create your models here.

class Subject(models.Model):
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        verbose_name='ユーザー'
    )
    name = models.CharField(
        max_length=50,
        verbose_name='科目名'
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = '科目'
        verbose_name_plural = '科目'
        #同じユーザーが同じ科目名を重複登録できないようにする
        unique_together = ('user','name')

    def __str__(self):
        return self.name

class StudyRecord(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='ユーザー')
    date = models.DateField(verbose_name='学習日')
    subject = models.ForeignKey(Subject, on_delete=models.SET_NULL,blank=True, null=True, verbose_name='科目名')
    start_time= models.TimeField(verbose_name='開始時刻')
    end_time = models.TimeField(verbose_name='終了時刻')
    content = models.TextField(verbose_name='学習内容', blank=True, null=True)
    memo = models.TextField(blank=True, null=True, verbose_name='メモ')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='作成日時')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新日時')

    COLOR_CHOICES = [
        ('primary', '■ 青'),
        ('success', '■ 緑'),
        ('warning', '■ 黄'),
        ('danger', '■ 赤'),
        ('info', '■ 水色'),
        ('secondary', '■ グレー'),
    ]
    color = models.CharField(
        max_length=20,
        choices=COLOR_CHOICES,
        default='primary',
        verbose_name='ラベルの色'
    )

    class Meta:
        ordering = ['-date', '-start_time']
        verbose_name = '勉強記録'
        verbose_name_plural = '勉強記録'

    def __str__(self):
        return f'{self.date}{self.subject}{self.user}'
    
    def study_duration(self):
        # 勉強時間を計算して返す
        from datetime import datetime
        start = datetime.combine(self.date, self.start_time)
        end = datetime.combine(self.date, self.end_time)
        duration = end - start
        return int(duration.total_seconds()/ 60)  #分単位で返す
    
class Goal(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        verbose_name='ユーザー'        
    )
    title = models.CharField(
        max_length=100,
        verbose_name='目標内容'
    )
    deadline = models.DateField(
        verbose_name='期限日'
    )
    craeted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = '目標'
        verbose_name_plural = '目標'

    def __str__(self):
        return f'{self.user.username}の目標: {self.title}'
    
    def days_left(self):
        from datetime import date
        delta = self.deadline - date.today()
        return delta.days
