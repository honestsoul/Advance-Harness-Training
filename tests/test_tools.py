"""Module 2. The numbers come from code, never from the model."""

import pytest


def test_sales_report_tents_october(agent_pkg):
    if not hasattr(agent_pkg.tools, "sales_report"):
        pytest.fail("tools.sales_report does not exist yet")
    r = agent_pkg.tools.sales_report("2026-10-01", "2026-10-31", category="tents")
    assert r["total_revenue"] == pytest.approx(212360.0)


def test_inventory_reports_out_of_stock(agent_pkg):
    if not hasattr(agent_pkg.tools, "check_inventory"):
        pytest.fail("tools.check_inventory does not exist yet")
    r = agent_pkg.tools.check_inventory("TH3305")
    assert r["units_available"] == 0 and r["restock_date"] == "2026-12-09"


def test_all_tools_registered(agent_pkg):
    names = {t.__name__ for t in agent_pkg.tools.TOOLS}
    assert {"get_order", "sales_report", "check_inventory", "shipping_status", "issue_refund"} <= names
