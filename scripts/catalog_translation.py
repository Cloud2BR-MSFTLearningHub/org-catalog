import hashlib
import json
import os
from pathlib import Path
import re
import tempfile
import urllib.request
import zipfile

LANGUAGES = ("es", "pt", "fr", "zh", "ja", "ko")
MODELS = {
    "es": ("1_0", "d698d0ef87ad70d5d184b7fa6965905bf4368f09a2bb9ffb165a79bac96af0c4"),
    "pt": ("1_9", "0c5350a2fa5b923de1346edc0d42e08e38bab2e33cede3a0b9a48eb4281ad8a9"),
    "fr": ("1_9", "3a65ed83364f4e7b06e30f9dd823db1934899ed3ce839e63f46dc7b09dc797b4"),
    "zh": ("1_9", "433e7c4f034d87fbe2353161e05f18646d7999452f801a4e1f0378522b9850ab"),
    "ja": ("1_1", "16300cc4eaa85320520cabcf433b63d01be40ef6966251de72043a083408f716"),
    "ko": ("1_1", "e03d8e65e6d44525ec5808c3409fcf8728c76c2c76925372b6d3dc3278de17fc"),
}


def validate_catalog(catalog, translated):
    repos = catalog.get("repos")
    if not isinstance(repos, list) or not repos:
        raise ValueError("Catalog must contain repositories")
    names = set()
    for repo in repos:
        name = repo.get("name")
        if not isinstance(name, str) or not name.strip() or name in names:
            raise ValueError(f"Invalid or duplicate repository name: {name!r}")
        names.add(name)
        for field in ("title", "url"):
            if not isinstance(repo.get(field), str) or not repo[field].strip():
                raise ValueError(f"{name}: missing {field}")
        if repo.get("private") or not isinstance(repo.get("description"), str):
            raise ValueError(f"{name}: invalid visibility or description")
        topics = repo.get("topics")
        if not isinstance(topics, list) or any(not isinstance(x, str) or not x.strip() for x in topics):
            raise ValueError(f"{name}: invalid source topics")
        if not translated:
            continue
        i18n = repo.get("i18n")
        if not isinstance(i18n, dict):
            raise ValueError(f"{name}: missing translations")
        for language in LANGUAGES:
            entry = i18n.get(language)
            if not isinstance(entry, dict):
                raise ValueError(f"{name}: missing {language} translation")
            for field in ("title", "description"):
                value = entry.get(field)
                if not isinstance(value, str) or (repo[field].strip() and not value.strip()):
                    raise ValueError(f"{name}: invalid {language} {field}")
            values = entry.get("topics")
            if not isinstance(values, list) or len(values) != len(topics):
                raise ValueError(f"{name}: invalid {language} topic count")
            if any(not isinstance(value, str) or not value.strip() for value in values):
                raise ValueError(f"{name}: empty {language} topic")
            if any("\ufffd" in value or "\u2581" in value for value in [entry["title"], entry["description"], *values]):
                raise ValueError(f"{name}: invalid characters in {language} translation")


def translate_catalog(current, cached, translate, committed=None):
    validate_catalog(current, translated=False)
    validate_catalog(cached, translated=True)
    old = {repo["name"]: repo for repo in cached["repos"]}
    if committed is not None:
        validate_catalog(committed, translated=True)
    preferred = {repo["name"]: repo for repo in committed["repos"]} if committed else {}
    pending = {language: set() for language in LANGUAGES}

    for repo in current["repos"]:
        prior = old.get(repo["name"])
        manual = preferred.get(repo["name"])
        repo["i18n"] = {}
        for language in LANGUAGES:
            previous = prior["i18n"][language] if prior else None
            entry = {"title": "", "description": "", "topics": []}
            for field in ("title", "description"):
                source = repo[field]
                if manual and source == manual[field]:
                    entry[field] = manual["i18n"][language][field]
                elif prior and source == prior[field]:
                    entry[field] = previous[field]
                elif source:
                    pending[language].add(source)
            cached_topics = dict(zip(prior["topics"], previous["topics"])) if prior else {}
            if manual:
                cached_topics.update(zip(manual["topics"], manual["i18n"][language]["topics"]))
            for topic in repo["topics"]:
                value = cached_topics.get(topic, "")
                entry["topics"].append(value)
                if not value:
                    pending[language].add(topic)
            repo["i18n"][language] = entry

    for language, texts in pending.items():
        if not texts:
            print(f"{language}: reused all translations")
            continue
        ordered = sorted(texts)
        values = translate(language, ordered)
        if len(values) != len(ordered) or any(not isinstance(value, str) or not value.strip() for value in values):
            raise ValueError(f"{language}: translation output is incomplete")
        replacements = dict(zip(ordered, values))
        for repo in current["repos"]:
            entry = repo["i18n"][language]
            for field in ("title", "description"):
                if repo[field] and not entry[field]:
                    entry[field] = replacements[repo[field]]
            entry["topics"] = [
                value or replacements[source]
                for source, value in zip(repo["topics"], entry["topics"])
            ]
        print(f"{language}: translated {len(ordered)} new or changed texts")
    validate_catalog(current, translated=True)
    return current


def offline_translate(language, texts):
    import ctranslate2
    import sentencepiece

    version, expected_hash = MODELS[language]
    cache = Path(os.environ.get("CATALOG_MODEL_CACHE", Path.home() / ".cache" / "org-catalog-models"))
    cache.mkdir(parents=True, exist_ok=True)
    archive = cache / f"en_{language}_{version}.argosmodel"
    if not archive.exists():
        url = f"https://argos-net.com/v1/translate-en_{language}-{version}.argosmodel"
        with tempfile.TemporaryDirectory(dir=cache) as directory:
            temporary = Path(directory) / "model.argosmodel"
            request = urllib.request.Request(url, headers={"User-Agent": "ArgosTranslate"})
            with urllib.request.urlopen(request, timeout=300) as response, temporary.open("wb") as out:
                while chunk := response.read(1024 * 1024):
                    out.write(chunk)
            with temporary.open("rb") as stream:
                if hashlib.file_digest(stream, "sha256").hexdigest() != expected_hash:
                    raise ValueError(f"{language}: downloaded model checksum mismatch")
            temporary.replace(archive)
    with archive.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != expected_hash:
            raise ValueError(f"{language}: cached model checksum mismatch")

    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        with zipfile.ZipFile(archive) as package:
            tokenizers = [name for name in package.namelist() if name.endswith("/sentencepiece.model")]
            if len(tokenizers) != 1:
                raise ValueError(f"{language}: unexpected model package")
            tokenizer = tokenizers[0]
            prefix = tokenizer.rsplit("/", 1)[0]
            if "/" in prefix or "\\" in prefix or prefix in (".", ".."):
                raise ValueError(f"{language}: invalid model package path")
            for member in package.namelist():
                if member == tokenizer or member.startswith(f"{prefix}/model/"):
                    destination = (root / member).resolve()
                    if not destination.is_relative_to(root.resolve()):
                        raise ValueError(f"{language}: unsafe model package path")
                    package.extract(member, root)
        model = root / prefix
        sp = sentencepiece.SentencePieceProcessor(model_file=str(model / "sentencepiece.model"))
        translator = ctranslate2.Translator(str(model / "model"), device="cpu", inter_threads=1, intra_threads=2)
        segments = [re.split(r"(?<=[.!?])\s+", text.replace("-", " ") if " " not in text else text) for text in texts]
        unique = sorted({segment for parts in segments for segment in parts if segment})
        results = translator.translate_batch(
            [sp.encode(segment, out_type=str) for segment in unique],
            beam_size=4,
            max_batch_size=16,
            max_decoding_length=512,
        )
        translated = {
            source: re.sub(r"\s+", " ", sp.decode(result.hypotheses[0]).replace("\u2581", " ")).strip()
            for source, result in zip(unique, results, strict=True)
        }
        return [" ".join(translated[segment] for segment in parts if segment) for parts in segments]


def main():
    source = Path("docs/catalog.json")
    cache = Path(os.environ["CATALOG_TRANSLATION_CACHE"])
    committed = Path(os.environ["CATALOG_COMMITTED_CACHE"])
    current = json.loads(source.read_text(encoding="utf-8"))
    previous = json.loads(cache.read_text(encoding="utf-8"))
    manual = json.loads(committed.read_text(encoding="utf-8"))
    result = translate_catalog(current, previous, offline_translate, committed=manual)
    source.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Validated translations for {len(result['repos'])} public repositories")


if __name__ == "__main__":
    main()
