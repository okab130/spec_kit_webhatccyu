"""
パンくずリスト用テンプレートタグ
"""
from django import template

register = template.Library()


@register.inclusion_tag('common/breadcrumb.html')
def render_breadcrumb(items):
    """
    パンくずリストをレンダリングする
    
    使用例:
        {% load breadcrumb_tags %}
        {% render_breadcrumb breadcrumb_items %}
    
    breadcrumb_items = [
        {'title': 'ホーム', 'url': '/'},
        {'title': '見積依頼一覧', 'url': '/quotations/'},
        {'title': '見積依頼詳細'},  # urlなしは現在のページ
    ]
    """
    return {'items': items}


@register.simple_tag
def breadcrumb_item(title, url=None):
    """
    パンくずリストのアイテムを作成
    
    使用例:
        {% load breadcrumb_tags %}
        {% breadcrumb_item 'ホーム' '/' as home %}
        {% breadcrumb_item '見積依頼一覧' '/quotations/' as quotations %}
        {% breadcrumb_item '見積依頼詳細' as current %}
        {% render_breadcrumb items %}
    """
    return {'title': title, 'url': url}
