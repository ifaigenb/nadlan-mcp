"""
Israel Real Estate MCP - Main Module

This module provides the GovmapClient class for interacting with the Israeli
government's public real estate data API (Govmap).
"""

from nadlan_mcp.govmap import GovmapClient


# Example usage functions
def main():
    """
    Example usage of the GovmapClient.
    """
    # Initialize client
    client = GovmapClient()

    # Example address search
    address = "סוקולוב 38 חולון"

    try:
        # Find recent deals for address
        deals = client.find_recent_deals_for_address(address, years_back=2)

        print(f"Found {len(deals)} deals for address: {address}")

        # Display first few deals
        for i, deal in enumerate(deals[:5]):
            print(f"\nDeal {i + 1}:")

            # Build address from available fields
            address_parts = []
            if deal.street_name:
                address_parts.append(deal.street_name)
            if deal.house_number:
                address_parts.append(str(deal.house_number))
            if deal.settlement_name_heb:
                address_parts.append(deal.settlement_name_heb)
            address = " ".join(address_parts) if address_parts else "N/A"

            print(f"  Address: {address}")
            print(f"  Date: {deal.deal_date.isoformat()}")
            print(f"  Price: {deal.deal_amount:,.0f} NIS")
            print(f"  Area: {deal.asset_area} m²" if deal.asset_area is not None else "  Area: N/A")
            print(f"  Type: {deal.property_type_description or 'N/A'}")
            print(f"  Neighborhood: {deal.neighborhood or 'N/A'}")

    except Exception as e:
        print(f"Error: {e}")


if __name__ == "__main__":
    main()
