"""
フォーム表示用カスタムテンプレートタグ
"""
from django import template
from django.utils.safestring import mark_safe

register = template.Library()


@register.inclusion_tag('components/form_field.html')
def render_field(field, show_label=True, col_class='col-md-6'):
    """
    フォームフィールドを統一されたスタイルでレンダリング
    
    使用例:
        {% load form_tags %}
        {% render_field form.field_name %}
        {% render_field form.field_name show_label=False %}
        {% render_field form.field_name col_class="col-md-12" %}
    """
    return {
        'field': field,
        'show_label': show_label,
        'col_class': col_class,
        'is_required': field.field.required if hasattr(field, 'field') else False,
        'field_type': field.field.widget.__class__.__name__ if hasattr(field, 'field') else 'TextInput',
    }


@register.filter
def add_class(field, css_class):
    """
    フィールドにCSSクラスを追加
    
    使用例:
        {{ form.field_name|add_class:"form-control" }}
    """
    return field.as_widget(attrs={"class": css_class})


@register.filter
def add_error_class(field):
    """
    エラーがある場合にis-invalidクラスを追加
    
    使用例:
        <input class="form-control {{ form.field_name|add_error_class }}">
    """
    if field.errors:
        return 'is-invalid'
    return ''


@register.filter
def field_type(field):
    """
    フィールドのウィジェットタイプを取得
    
    使用例:
        {% if form.field_name|field_type == "CheckboxInput" %}
    """
    return field.field.widget.__class__.__name__


@register.filter
def is_checkbox(field):
    """
    チェックボックスフィールドかどうかを判定
    
    使用例:
        {% if form.field_name|is_checkbox %}
    """
    widget_name = field.field.widget.__class__.__name__
    return widget_name in ['CheckboxInput', 'CheckboxSelectMultiple']


@register.filter
def is_select(field):
    """
    セレクトフィールドかどうかを判定
    
    使用例:
        {% if form.field_name|is_select %}
    """
    widget_name = field.field.widget.__class__.__name__
    return widget_name in ['Select', 'SelectMultiple']


@register.filter
def is_file(field):
    """
    ファイルフィールドかどうかを判定
    
    使用例:
        {% if form.field_name|is_file %}
    """
    widget_name = field.field.widget.__class__.__name__
    return widget_name in ['FileInput', 'ClearableFileInput']


@register.simple_tag
def form_errors(form):
    """
    フォーム全体のエラーを表示
    
    使用例:
        {% form_errors form %}
    """
    if not form.errors:
        return ''
    
    html = '<div class="alert alert-danger alert-dismissible fade show" role="alert">'
    html += '<i class="bi bi-exclamation-triangle-fill me-2"></i>'
    html += '<strong>入力内容に誤りがあります。以下の項目を確認してください。</strong>'
    html += '<button type="button" class="btn-close" data-bs-dismiss="alert"></button>'
    html += '<ul class="mb-0 mt-2">'
    
    # フィールドエラー
    for field_name, errors in form.errors.items():
        if field_name == '__all__':
            for error in errors:
                html += f'<li>{error}</li>'
        else:
            field = form[field_name]
            field_label = field.label if field.label else field_name
            for error in errors:
                html += f'<li><strong>{field_label}:</strong> {error}</li>'
    
    html += '</ul></div>'
    return mark_safe(html)


@register.simple_tag
def formset_errors(formset):
    """
    フォームセット全体のエラーを表示
    
    使用例:
        {% formset_errors formset %}
    """
    if not formset.errors and not formset.non_form_errors():
        return ''
    
    html = '<div class="alert alert-danger alert-dismissible fade show" role="alert">'
    html += '<i class="bi bi-exclamation-triangle-fill me-2"></i>'
    html += '<strong>明細の入力内容に誤りがあります。</strong>'
    html += '<button type="button" class="btn-close" data-bs-dismiss="alert"></button>'
    html += '<ul class="mb-0 mt-2">'
    
    # 非フォームエラー
    for error in formset.non_form_errors():
        html += f'<li>{error}</li>'
    
    # 各フォームのエラー
    for i, form_errors in enumerate(formset.errors):
        if form_errors:
            html += f'<li><strong>明細 {i + 1}:</strong>'
            html += '<ul>'
            for field_name, errors in form_errors.items():
                for error in errors:
                    html += f'<li>{field_name}: {error}</li>'
            html += '</ul></li>'
    
    html += '</ul></div>'
    return mark_safe(html)


@register.inclusion_tag('components/field_help.html')
def field_help(field):
    """
    フィールドのヘルプテキストを表示
    
    使用例:
        {% field_help form.field_name %}
    """
    return {
        'help_text': field.help_text if hasattr(field, 'help_text') else '',
    }


@register.filter
def placeholder(field, text):
    """
    フィールドにplaceholder属性を追加
    
    使用例:
        {{ form.field_name|placeholder:"入力してください" }}
    """
    return field.as_widget(attrs={"placeholder": text})


@register.filter
def attr(field, args):
    """
    フィールドに任意の属性を追加
    
    使用例:
        {{ form.field_name|attr:"data-toggle:tooltip,title:ヘルプテキスト" }}
    """
    attrs = {}
    for pair in args.split(','):
        if ':' in pair:
            key, val = pair.split(':', 1)
            attrs[key.strip()] = val.strip()
    return field.as_widget(attrs=attrs)
