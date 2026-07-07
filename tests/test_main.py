"""Regression tests for the Pydantic-model based command-line example."""

from datetime import date

from nadlan_mcp.govmap.models import Deal
from nadlan_mcp.main import main


def test_main_displays_pydantic_deal_attributes(monkeypatch, capsys):
    """The example client consumes Deal attributes rather than legacy dictionaries."""

    class StubClient:
        def find_recent_deals_for_address(self, address, years_back):
            assert years_back == 2
            return [
                Deal(
                    objectid=1,
                    deal_amount=1_500_000,
                    deal_date=date(2025, 1, 15),
                    asset_area=75,
                    street_name="Example Street",
                    house_number="12",
                    settlement_name_heb="Example City",
                    property_type_description="Apartment",
                    neighborhood="Central",
                )
            ]

    monkeypatch.setattr("nadlan_mcp.main.GovmapClient", StubClient)

    main()

    output = capsys.readouterr().out
    assert "Found 1 deals" in output
    assert "Address: Example Street 12 Example City" in output
    assert "Date: 2025-01-15" in output
    assert "Price: 1,500,000 NIS" in output
    assert "Area: 75.0" in output
