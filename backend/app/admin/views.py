from flask_admin.contrib.sqla import ModelView
from flask_admin.form import JSONField


class RouterAdminView(ModelView):
    column_list = ['slug', 'brand', 'model', 'series', 'price_cny',
                   'wifi_generation', 'cpu_model', 'flashable',
                   'cpu_score', 'signal_score']
    column_filters = ['brand', 'wifi_generation', 'flashable', 'cpu_model']
    column_searchable_list = ['model', 'brand', 'cpu_model', 'slug']
    column_sortable_list = ['brand', 'model', 'price_cny', 'cpu_score', 'signal_score']
    column_labels = {
        'slug': 'Slug',
        'brand': '品牌',
        'model': '型号',
        'series': '系列',
        'price_cny': '京东价格',
        'wifi_generation': 'WiFi代际',
        'cpu_model': 'CPU型号',
        'flashable': '可刷机',
        'cpu_score': 'CPU评分',
        'signal_score': '信号评分',
    }
    form_widget_args = {
        'specs': {'rows': 10},
        'features': {'rows': 6},
        'content': {'rows': 10},
        'commerce': {'rows': 5},
        'sources': {'rows': 6},
    }
    can_export = True
    page_size = 50
