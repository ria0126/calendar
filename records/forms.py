from django import forms
from .models import StudyRecord, Subject
from .models import Goal

# 1. 科目登録用のフォーム（★これが views.py で読み込もうとしている SubjectForm です）
class SubjectForm(forms.ModelForm):
    class Meta:
        model = Subject
        fields = ['name']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '例: Python、英語、数学'}),
        }

class StudyRecordForm(forms.ModelForm):
    class Meta:
        model = StudyRecord
        # 画面から入力させる項目を指定（userはログインユーザーを自動設定するので除外）
        fields = ['date', 'subject', 'start_time', 'end_time', 'color', 'content', 'memo']
        
        # HTMLの入力タイプ（カレンダーや時刻選択）を指定する
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'start_time': forms.TimeInput(attrs={'type': 'time', 'class': 'form-control'}),
            'end_time': forms.TimeInput(attrs={'type': 'time', 'class': 'form-control'}),
            'subject': forms.Select(attrs={'class' : 'form-select'}),
            'color': forms.Select(attrs={'class': 'form-select color-select'}),            
            'content': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': '学んだ内容を具体的に記入'}),
            'memo': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': '気づきやメモ（任意）'}),
        }
    
    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        
        if user:
            self.fields['subject'].queryset = Subject.objects.filter(user=user)
        # プルダウンの各選択肢（option）に、Bootstrapの色クラスを属性として埋め込む
        # これにより、HTML側で色を判別できるようになります
        color_classes = {
            'primary': 'bg-primary text-white',
            'success': 'bg-success text-white',
            'warning': 'bg-warning text-dark',
            'danger': 'bg-danger text-white',
            'info': 'bg-info text-dark',
            'secondary': 'bg-secondary text-white',
        }
        # 選択肢のHTMLタグにクラスを付与する
        for value, text in self.fields['color'].choices:
            if value in color_classes:
                # 各optionタグに class="bg-xxx" を付与
                self.fields['color'].widget.create_option(
                    'color', value, text, False, None, 
                    attrs={'class': color_classes[value]}
                )

class GoalForm(forms.ModelForm):
    class Meta:
        model = Goal
        fields = ['title','deadline']
        widgets = {
            'title':forms.TextInput(attrs={'class':'form-control', 'placeholder':'例：基本情報に合格する'}),
            'deadline':forms.DateInput(attrs={'type':'date','class':'form-control'}),
        }