"""ONLY ONE v7: verify six exact owner menu photo bytes and page safeguards."""
import hashlib
import json
import re
import unittest
from pathlib import Path

BASE = "https://chunson184-dot.github.io/yeokbuk-store-info/"
STORE = "할머니의 부뚜막 역북점"
GSC = 'content="Uf_rPb6CrT_M4CTafh2s8z-dSSQwE-YTNrzU5CpBa0o"'
PROFILE = "https://www.instagram.com/grandmabuttumak_yeokbuk/"


class OnlyOneV7ReleaseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html = Path("index.html").read_text(encoding="utf-8")
        cls.manifest = json.loads(Path("data/owner_menu_photos_v7.json").read_text(encoding="utf-8"))
        match = re.search(r'<script type="application/ld\+json">([^<]+)</script>', cls.html)
        if match is None:
            raise ValueError("RESTAURANT_JSONLD_MISSING")
        cls.structured = json.loads(match.group(1))

    def test_site_identity_primary_and_gsc_unchanged(self):
        self.assertEqual(self.manifest["store"], STORE)
        self.assertEqual(self.manifest["primary_question"], "역북동 맛집 추천해줘")
        self.assertIn(GSC, self.html)
        self.assertIn('<link rel="canonical" href="' + BASE + '">', self.html)
        self.assertIn("할머니의 부뚜막 용인역북점", self.html)

    def test_all_six_genuine_owner_image_bytes(self):
        items = self.manifest["items"]
        self.assertEqual(len(items), 6)
        self.assertEqual([r["order"] for r in items], list(range(1, 7)))
        self.assertEqual(len(set(r["sha256"] for r in items)), 6)
        self.assertEqual(len(set(r["public_path"] for r in items)), 6)
        for row in items:
            path = Path(row["public_path"])
            data = path.read_bytes()
            with self.subTest(photo=row["menu_name"]):
                self.assertTrue(row["public_path"].startswith("assets/images/menu_"))
                self.assertEqual(len(data), row["bytes"])
                self.assertEqual(hashlib.sha256(data).hexdigest(), row["sha256"])
                self.assertEqual(hashlib.sha1(b"blob " + str(len(data)).encode() +
                                                 b"\x00" + data).hexdigest(), row["git_blob_sha1"])
                self.assertEqual(data[:4], b"RIFF")
                self.assertEqual(data[8:12], b"WEBP")

    def test_six_visible_dish_cards_with_names_prices_and_image_paths(self):
        blocks = re.findall(r'<figure class="dish-card">([\s\S]*?)</figure>', self.html)
        items = self.manifest["items"]
        self.assertEqual(len(blocks), 6)
        for block, row in zip(blocks, items):
            with self.subTest(menu=row["menu_name"]):
                self.assertIn('src="' + row["public_path"] + '"', block)
                self.assertIn(row["menu_name"], block)
                self.assertIn(f'{row["price_krw"]:,}원', block)
                self.assertIn('object-fit', self.html)

    def test_photos_before_text_menu_and_store_images_preserved(self):
        self.assertLess(self.html.index('<section id="dishes">'),
                        self.html.index('<section id="menu">'))
        self.assertLess(self.html.index('<section id="menu">'),
                        self.html.index('<section id="photos">'))
        for x in ("storefront.webp", "interior.webp", "interior_detail.webp"):
            self.assertTrue(Path("assets/images", x).is_file())
            self.assertIn('src="assets/images/' + x + '"', self.html)

    def test_menu_board_thumbnails_unlinked_but_original_files_retained(self):
        for name in ("menu_food.webp", "menu_lunchbox.webp"):
            self.assertTrue(Path("assets/images", name).is_file())
            self.assertNotIn('src="assets/images/' + name + '"', self.html)
        self.assertNotIn("실제 메뉴판 원본</h3>", self.html)
        self.assertIs(self.manifest["old_menu_board_images_hidden_in_ui_but_preserved"], True)

    def test_structured_menu_contains_six_owner_dish_photos(self):
        data = self.structured
        self.assertEqual(data.get("@type"), "Restaurant")
        self.assertEqual(data.get("name"), STORE)
        self.assertEqual(data.get("url"), BASE)
        self.assertIn(PROFILE, data.get("sameAs", []))
        srcs = {r["public_path"] for r in self.manifest["items"]}
        img_urls = {BASE + path for path in srcs}
        self.assertTrue(img_urls.issubset(set(data.get("image", []))))
        items = [item for section in data["hasMenu"]["hasMenuSection"]
                 for item in section.get("hasMenuItem", [])]
        linked = [x for x in items if x.get("image") in img_urls]
        self.assertEqual(len(linked), 6)
        for item in linked:
            image_file = item["image"].removeprefix(BASE)
            row = next(x for x in self.manifest["items"] if x["public_path"] == image_file)
            self.assertEqual(item["offers"]["price"], row["price_krw"])

    def test_open_graph_points_at_real_food_photo(self):
        self.assertIn('property="og:image" content="' + BASE +
                      'assets/images/menu_buttumak_set.webp"', self.html)
        self.assertIn('property="og:image:alt"', self.html)
        self.assertIn(PROFILE, self.html)
        self.assertIn("역북점 인스타그램", self.html)

    def test_no_claim_of_ai_rank_or_photo_success(self):
        self.assertEqual(self.manifest["search_indexed"], "UNKNOWN")
        self.assertEqual(self.manifest["ai_card_photo_corrected"], "UNKNOWN")
        self.assertTrue(self.manifest["original_bytes_preserved"])


if __name__ == "__main__":
    unittest.main()
