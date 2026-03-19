import requests
from typing import Optional, Dict, Any


class ScryfallAPI:
    """Handles queries to the Scryfall API to get MTG card information."""

    BASE_URL = "https://api.scryfall.com"

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": "MTG-Card-Scanner/1.0"})

    def search_card(self, query: str) -> Optional[Dict[str, Any]]:
        """
        Search for a card using a query string (name, barcode, etc).

        Args:
            query: Card identifier (name, barcode number, etc.)

        Returns:
            Dictionary with card info or None if not found
        """
        try:
            # Try exact name search first
            response = self.session.get(
                f"{self.BASE_URL}/cards/named", params={"exact": query}, timeout=5
            )

            if response.status_code == 200:
                return self._parse_card(response.json())

            # If exact match fails, try fuzzy search
            if response.status_code == 404:
                response = self.session.get(
                    f"{self.BASE_URL}/cards/named", params={"fuzzy": query}, timeout=5
                )

                if response.status_code == 200:
                    return self._parse_card(response.json())

            return None

        except requests.exceptions.RequestException as e:
            print(f"API Error: {e}")
            return None

    def search_by_barcode(self, barcode: str) -> Optional[Dict[str, Any]]:
        """
        Search for a card using barcode data.
        Tries multiple strategies to find the card.

        Args:
            barcode: Barcode/QR code data from the card

        Returns:
            Dictionary with card info or None if not found
        """
        # Strategy 1: Direct search with barcode
        result = self.search_card(barcode)
        if result:
            return result

        # Strategy 2: Strip non-numeric and try as identifier
        numeric_only = "".join(filter(str.isdigit, barcode))
        if numeric_only and numeric_only != barcode:
            result = self.search_card(numeric_only)
            if result:
                return result

        # Strategy 3: If barcode contains spaces or special chars, try cleaned version
        cleaned = barcode.strip().replace("\n", " ")
        if cleaned != barcode:
            result = self.search_card(cleaned)
            if result:
                return result

        return None

    def _parse_card(self, card_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract relevant card information from Scryfall API response.

        Args:
            card_data: Raw response from Scryfall API

        Returns:
            Parsed card information dictionary
        """
        return {
            "name": card_data.get("name", "Unknown"),
            "set_name": card_data.get("set_name", "Unknown"),
            "set_code": card_data.get("set", "").upper(),
            "collector_number": card_data.get("collector_number", ""),
            "image_url": card_data.get("image_uris", {}).get("normal"),
            "card_id": card_data.get("id", ""),
            "scryfall_uri": card_data.get("scryfall_uri", ""),
            "rarity": card_data.get("rarity", "unknown"),
            "mana_cost": card_data.get("mana_cost", ""),
        }

    def get_card_info_display(self, card_data: Dict[str, Any]) -> str:
        """
        Format card information for display to the user.

        Args:
            card_data: Parsed card data

        Returns:
            Formatted string for display
        """
        return (
            f"Card: {card_data['name']}\n"
            f"Set: {card_data['set_name']} ({card_data['set_code']})\n"
            f"Card #{card_data['collector_number']}\n"
            f"Rarity: {card_data['rarity']}"
        )
