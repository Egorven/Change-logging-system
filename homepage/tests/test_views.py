from django.test import TestCase
from django.urls import resolve, reverse
from django.views.generic import TemplateView

from changelog.mixins import DataMixin
from homepage.views import HomeView


class HomeViewTests(TestCase):
    def test_homepage_uses_template_view_and_data_mixin_title(self):
        url = reverse("homepage:index")
        response = self.client.get(url)
        view_class = resolve(url).func.view_class

        self.assertIsInstance(view_class, type)
        self.assertTrue(issubclass(view_class, TemplateView))
        self.assertIs(view_class, HomeView)
        self.assertEqual(response.context["page_title"], "ChangeLog Tracker")

    def test_data_mixin_adds_configured_extra_context(self):
        mixin = HomeView()
        mixin.extra_context = {"custom_value": "Дополнительное значение"}

        context = mixin.get_mixin_context({})

        self.assertIsInstance(mixin, DataMixin)
        self.assertEqual(context["page_title"], "ChangeLog Tracker")
        self.assertEqual(
            context["custom_value"], "Дополнительное значение"
        )
