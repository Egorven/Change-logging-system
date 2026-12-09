"""Общие примеси классовых представлений проекта."""


class DataMixin:
    """Общие заголовки, контекст и настройки пагинации."""

    title_page = ""
    paginate_by = 5
    extra_context = None

    def get_page_title(self):
        return self.title_page

    def get_mixin_context(self, context, **kwargs):
        context["page_title"] = self.get_page_title()
        context.update(self.extra_context or {})
        context.update(kwargs)
        return context

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        return self.get_mixin_context(context)
