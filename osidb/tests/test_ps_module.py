import pytest

from osidb.tests.factories import PsModuleFactory

pytestmark = pytest.mark.django_db


class TestComponentOverrideWildcard:
    """Test wildcard pattern support in component_overrides matching."""

    def test_exact_match(self):
        ps_module = PsModuleFactory(
            component_overrides={"httpd": "Webserver"},
        )
        assert ps_module.has_component_override("httpd") is True
        assert ps_module.get_component_override("httpd") == "Webserver"

    def test_no_match(self):
        ps_module = PsModuleFactory(
            component_overrides={"httpd": "Webserver"},
        )
        assert ps_module.has_component_override("curl") is False
        assert ps_module.get_component_override("curl") is None

    def test_empty_overrides(self):
        ps_module = PsModuleFactory(component_overrides={})
        assert ps_module.has_component_override("anything") is False

    def test_dict_value_with_sub_component(self):
        ps_module = PsModuleFactory(
            component_overrides={
                "webhook-container": {
                    "component": "Networking",
                    "sub_component": "Webhooks",
                }
            },
        )
        assert ps_module.get_component_override("webhook-container") == "Networking"
        assert ps_module.subcomponent("webhook-container") == "Webhooks"

    def test_wildcard_match(self):
        ps_module = PsModuleFactory(
            component_overrides={"*/widget-*": "widgets"},
        )
        assert ps_module.has_component_override("product-v2/widget-rhel9") is True
        assert ps_module.get_component_override("product-v2/widget-rhel9") == "widgets"

    def test_wildcard_no_match(self):
        ps_module = PsModuleFactory(
            component_overrides={"*/widget-*": "widgets"},
        )
        assert ps_module.has_component_override("gadget-container") is False
        assert ps_module.has_component_override("some-component") is False

    def test_wildcard_star_requires_one_or_more_chars(self):
        ps_module = PsModuleFactory(
            component_overrides={"widget-*": "widgets"},
        )
        assert ps_module.has_component_override("widget-rhel9") is True
        assert ps_module.has_component_override("widget-") is False

    def test_exact_match_takes_precedence_over_wildcard(self):
        ps_module = PsModuleFactory(
            component_overrides={
                "widget-container": "exact-team",
                "*/widget-*": "wildcard-team",
            },
        )
        assert ps_module.get_component_override("widget-container") == "exact-team"
        assert (
            ps_module.get_component_override("product-v2/widget-rhel9")
            == "wildcard-team"
        )

    def test_wildcard_with_dict_value(self):
        ps_module = PsModuleFactory(
            component_overrides={
                "*/widget-*": {
                    "component": "widgets",
                    "sub_component": "Minimal",
                }
            },
        )
        assert (
            ps_module.get_component_override("product-v2/widget-rhel9") == "widgets"
        )
        assert ps_module.subcomponent("product-v2/widget-rhel9") == "Minimal"

    def test_wildcard_subcomponent_returns_none_for_string_value(self):
        ps_module = PsModuleFactory(
            component_overrides={"*/widget-*": "widgets"},
        )
        assert ps_module.subcomponent("product-v2/widget-rhel9") is None

    def test_multiple_wildcard_patterns(self):
        ps_module = PsModuleFactory(
            component_overrides={
                "widget-container": "widgets",
                "*/widget-*": "widgets",
                "gadget-container": "gadgets",
                "*/gadget-*": "gadgets",
                "wrench": "tools",
            },
        )
        # Exact matches
        assert ps_module.get_component_override("widget-container") == "widgets"
        assert ps_module.get_component_override("gadget-container") == "gadgets"
        assert ps_module.get_component_override("wrench") == "tools"
        # Wildcard matches
        assert (
            ps_module.get_component_override("product-v2/widget-rhel9") == "widgets"
        )
        assert (
            ps_module.get_component_override("product-v3/gadget-rhel9") == "gadgets"
        )
        # No match
        assert ps_module.has_component_override("hammer") is False

    def test_middle_wildcard(self):
        ps_module = PsModuleFactory(
            component_overrides={"foo-*-bar": "foobar-team"},
        )
        assert ps_module.has_component_override("foo-11-bar") is True
        assert ps_module.has_component_override("foo-17-bar") is True
        assert ps_module.has_component_override("foo--bar") is False
        assert ps_module.has_component_override("bar") is False
