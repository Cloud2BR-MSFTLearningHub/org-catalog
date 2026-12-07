import copy
import importlib.util
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location(
    "catalog_translation", Path(__file__).resolve().parents[1] / "scripts" / "catalog_translation.py"
)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def catalog():
    return {
        "repos": [{
            "name": "sample",
            "title": "Original title",
            "description": "Original description",
            "url": "https://github.com/example/sample",
            "topics": ["alpha", "beta"],
            "private": False,
            "i18n": {
                lang: {
                    "title": f"{lang} title",
                    "description": f"{lang} description",
                    "topics": [f"{lang} alpha", f"{lang} beta"],
                }
                for lang in module.LANGUAGES
            },
        }],
    }


class TranslationTests(unittest.TestCase):
    def test_unchanged_content_reuses_translations_without_model(self):
        old = catalog()
        current = copy.deepcopy(old)
        current["repos"][0].pop("i18n")

        def unexpected(*args):
            raise AssertionError("Unchanged content should not be translated")

        result = module.translate_catalog(current, old, unexpected)
        self.assertEqual(result["repos"][0]["i18n"], old["repos"][0]["i18n"])

    def test_changed_fields_and_reordered_topics(self):
        old = catalog()
        current = copy.deepcopy(old)
        current["repos"][0].update(description="New description", topics=["beta", "gamma", "alpha"])
        calls = {}

        def translate(lang, texts):
            calls[lang] = texts
            return [f"{lang}:{text}" for text in texts]

        result = module.translate_catalog(current, old, translate)
        self.assertEqual(calls["es"], ["New description", "gamma"])
        self.assertEqual(result["repos"][0]["i18n"]["es"], {
            "title": "es title",
            "description": "es:New description",
            "topics": ["es beta", "es:gamma", "es alpha"],
        })

    def test_incomplete_translation_fails(self):
        old = catalog()
        current = copy.deepcopy(old)
        current["repos"][0]["description"] = "New description"
        with self.assertRaisesRegex(ValueError, "incomplete"):
            module.translate_catalog(current, old, lambda lang, texts: [""] * len(texts))

    def test_new_repository_with_empty_description(self):
        old = catalog()
        current = copy.deepcopy(old)
        current["repos"].append({
            "name": "new",
            "title": "New title",
            "description": "",
            "url": "https://github.com/example/new",
            "topics": ["new-topic"],
            "private": False,
        })
        result = module.translate_catalog(current, old, lambda lang, texts: [f"{lang}:{text}" for text in texts])
        self.assertEqual(result["repos"][1]["i18n"]["es"], {
            "title": "es:New title", "description": "", "topics": ["es:new-topic"]
        })

    def test_committed_corrections_override_published_translations(self):
        published = catalog()
        committed = catalog()
        committed["repos"][0]["i18n"]["es"]["title"] = "Corrected title"
        committed["repos"][0]["i18n"]["es"]["topics"][0] = "Corrected topic"
        current = catalog()
        result = module.translate_catalog(current, published, lambda lang, texts: texts, committed)
        self.assertEqual(result["repos"][0]["i18n"]["es"]["title"], "Corrected title")
        self.assertEqual(result["repos"][0]["i18n"]["es"]["topics"][0], "Corrected topic")

    def test_duplicate_names_and_invalid_cached_topics_fail(self):
        old = catalog()
        current = copy.deepcopy(old)
        current["repos"].append(copy.deepcopy(current["repos"][0]))
        with self.assertRaisesRegex(ValueError, "duplicate"):
            module.translate_catalog(current, old, lambda lang, texts: texts)
        current["repos"].pop()
        old["repos"][0]["i18n"]["es"]["topics"].pop()
        with self.assertRaisesRegex(ValueError, "topic count"):
            module.translate_catalog(current, old, lambda lang, texts: texts)


if __name__ == "__main__":
    unittest.main()
