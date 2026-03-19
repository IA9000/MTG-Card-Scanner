import csv
import os
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List


class CSVStorage:
    """Handles storing scan results in CSV format."""

    def __init__(self, output_dir: str = "scanned"):
        self.output_dir = output_dir
        self.csv_file = os.path.join(output_dir, "cards.csv")

        # Create output directory if it doesn't exist
        Path(output_dir).mkdir(parents=True, exist_ok=True)

        # Initialize CSV with headers if it doesn't exist
        self._initialize_csv()

    def _initialize_csv(self):
        """Create CSV file with headers if it doesn't exist."""
        if not os.path.exists(self.csv_file):
            with open(self.csv_file, "w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=self._get_fieldnames())
                writer.writeheader()

    @staticmethod
    def _get_fieldnames() -> List[str]:
        """Return the CSV fieldnames."""
        return [
            "timestamp",
            "card_name",
            "set_name",
            "set_code",
            "collector_number",
            "foil",
            "card_id",
            "rarity",
        ]

    def save_scan(self, card_data: Dict[str, Any], is_foil: bool) -> bool:
        """
        Save a single card scan to the CSV file.

        Args:
            card_data: Dictionary with card information from Scryfall API
            is_foil: Boolean indicating if the card is foil

        Returns:
            True if successful, False otherwise
        """
        try:
            row = {
                "timestamp": datetime.now().isoformat(),
                "card_name": card_data.get("name", ""),
                "set_name": card_data.get("set_name", ""),
                "set_code": card_data.get("set_code", ""),
                "collector_number": card_data.get("collector_number", ""),
                "foil": "Yes" if is_foil else "No",
                "card_id": card_data.get("card_id", ""),
                "rarity": card_data.get("rarity", ""),
            }

            with open(self.csv_file, "a", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=self._get_fieldnames())
                writer.writerow(row)

            return True

        except Exception as e:
            print(f"Error saving to CSV: {e}")
            return False

    def load_existing_scans(self) -> List[Dict[str, Any]]:
        """
        Load existing scans from the CSV file.

        Returns:
            List of dictionaries representing each scan
        """
        scans = []

        try:
            if os.path.exists(self.csv_file):
                with open(self.csv_file, "r", encoding="utf-8") as f:
                    reader = csv.DictReader(f)
                    scans = list(reader)

        except Exception as e:
            print(f"Error reading CSV: {e}")

        return scans

    def get_scan_count(self) -> int:
        """Get the total number of scans recorded."""
        return len(self.load_existing_scans())
