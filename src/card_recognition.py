import cv2
import numpy as np
import requests
import os
from pathlib import Path
import json
from typing import Optional, Dict, Tuple, List


class CardRecognition:
    """Matches MTG card images against Scryfall database using image recognition."""

    def __init__(self, cache_dir: str = "card_cache"):
        self.cache_dir = cache_dir
        Path(cache_dir).mkdir(parents=True, exist_ok=True)

        # Use ORB (free alternative to SIFT)
        self.orb = cv2.ORB_create(nfeatures=500)
        self.bf_matcher = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=False)

        self.scryfall_api = "https://api.scryfall.com"
        self.card_image_cache = {}

    def search_card_by_image(self, card_image: np.ndarray) -> Optional[Dict]:
        """
        Search for a card by matching its image against known cards.

        Args:
            card_image: The extracted card image as a numpy array

        Returns:
            Card info from Scryfall or None if no match found
        """
        if card_image is None or card_image.size == 0:
            return None

        # Get features from the input image
        input_kp, input_des = self.orb.detectAndCompute(card_image, None)

        if input_des is None or len(input_kp) < 5:
            print("Not enough features detected in card image")
            return None

        # Try to match against popular cards first
        best_match = None
        best_score = 0

        # Get a list of card names to search from Scryfall
        card_names = self._get_card_list()

        for card_name in card_names[:100]:  # Limit searches to avoid timeout
            card_info = self._match_card_image(
                card_name, card_image, input_kp, input_des
            )

            if card_info and card_info.get("score", 0) > best_score:
                best_match = card_info
                best_score = card_info.get("score", 0)

        if best_match and best_score > 10:  # Threshold for confidence
            return best_match

        return None

    def _match_card_image(
        self, card_name: str, input_image: np.ndarray, input_kp, input_des
    ) -> Optional[Dict]:
        """
        Try to match the input image against a specific card from Scryfall.
        """
        try:
            # Get card image from Scryfall
            card_data = self._get_card_from_scryfall(card_name)

            if not card_data or not card_data.get("image_url"):
                return None

            # Download and cache the card image
            card_image = self._get_card_image(card_data["image_url"], card_name)

            if card_image is None:
                return None

            # Resize to match input image size for better comparison
            card_image = cv2.resize(
                card_image, (input_image.shape[1], input_image.shape[0])
            )

            # Get features from Scryfall card image
            db_kp, db_des = self.orb.detectAndCompute(card_image, None)

            if db_des is None:
                return None

            # Match features
            matches = self.bf_matcher.knnMatch(input_des, db_des, k=2)

            # Apply Lowe's ratio test to filter good matches
            good_matches = []
            for match_pair in matches:
                if len(match_pair) == 2:
                    m, n = match_pair
                    if m.distance < 0.75 * n.distance:
                        good_matches.append(m)

            # Score based on number of good matches
            score = len(good_matches)

            if score > 10:
                card_data["score"] = score
                return card_data

            return None

        except Exception as e:
            print(f"Error matching {card_name}: {e}")
            return None

    def _get_card_from_scryfall(self, card_name: str) -> Optional[Dict]:
        """Get card information from Scryfall API."""
        try:
            response = requests.get(
                f"{self.scryfall_api}/cards/named",
                params={"exact": card_name},
                timeout=5,
            )

            if response.status_code == 200:
                data = response.json()
                return {
                    "name": data.get("name"),
                    "set_name": data.get("set_name"),
                    "set_code": data.get("set", "").upper(),
                    "collector_number": data.get("collector_number"),
                    "image_url": data.get("image_uris", {}).get("normal"),
                    "card_id": data.get("id"),
                    "rarity": data.get("rarity", "unknown"),
                    "mana_cost": data.get("mana_cost", ""),
                }
        except Exception as e:
            print(f"Scryfall API error for {card_name}: {e}")

        return None

    def _get_card_image(self, image_url: str, card_name: str) -> Optional[np.ndarray]:
        """Download and cache card image from Scryfall."""
        try:
            # Create safe filename
            safe_name = "".join(
                c for c in card_name if c.isalnum() or c in (" ", "_")
            ).rstrip()
            cache_file = os.path.join(self.cache_dir, f"{safe_name}.jpg")

            # Return from cache if available
            if os.path.exists(cache_file):
                img = cv2.imread(cache_file)
                if img is not None:
                    return cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

            # Download image
            response = requests.get(image_url, timeout=5)
            if response.status_code == 200:
                # Convert to OpenCV format
                nparr = np.frombuffer(response.content, np.uint8)
                img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

                # Cache the image
                cv2.imwrite(cache_file, img)

                # Convert to grayscale for feature matching
                return cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

        except Exception as e:
            print(f"Error downloading card image: {e}")

        return None

    def _get_card_list(self) -> List[str]:
        """Get a list of popular MTG cards to search against."""
        # Return popular MTG card names as a starting point
        # In a real implementation, you might fetch all unique cards or use a database
        popular_cards = [
            "Black Lotus",
            "Ancestral Recall",
            "Time Walk",
            "Timetwister",
            "Shivan Dragon",
            "Lightning Bolt",
            "Dark Ritual",
            "Giant Growth",
            "Armageddon",
            "Serra Angel",
            "Terror",
            "Counterspell",
            "Mox Jet",
            "Mox Pearl",
            "Mox Sapphire",
            "Mox Platinum",
            "Mox Emerald",
            "Fireball",
            "Regeneration",
            "Saproling",
            "Mind Twist",
            "Channel",
            "Consecrate",
            "Balance",
            "Lich",
            "Wrath of God",
        ]
        return popular_cards

    def search_card_by_name(self, card_name: str) -> Optional[Dict]:
        """
        Fallback: Search for a card by name if image recognition fails.
        """
        try:
            # Try exact match first
            response = requests.get(
                f"{self.scryfall_api}/cards/named",
                params={"exact": card_name},
                timeout=5,
            )

            if response.status_code == 200:
                data = response.json()
                return {
                    "name": data.get("name"),
                    "set_name": data.get("set_name"),
                    "set_code": data.get("set", "").upper(),
                    "collector_number": data.get("collector_number"),
                    "image_url": data.get("image_uris", {}).get("normal"),
                    "card_id": data.get("id"),
                    "rarity": data.get("rarity", "unknown"),
                    "mana_cost": data.get("mana_cost", ""),
                }

            # Try fuzzy match
            response = requests.get(
                f"{self.scryfall_api}/cards/named",
                params={"fuzzy": card_name},
                timeout=5,
            )

            if response.status_code == 200:
                data = response.json()
                return {
                    "name": data.get("name"),
                    "set_name": data.get("set_name"),
                    "set_code": data.get("set", "").upper(),
                    "collector_number": data.get("collector_number"),
                    "image_url": data.get("image_uris", {}).get("normal"),
                    "card_id": data.get("id"),
                    "rarity": data.get("rarity", "unknown"),
                    "mana_cost": data.get("mana_cost", ""),
                }

        except Exception as e:
            print(f"Error searching for {card_name}: {e}")

        return None
