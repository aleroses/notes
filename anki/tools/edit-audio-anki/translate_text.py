"""Translate subtitle lines with Google, DeepL, or not at all."""

from __future__ import annotations


def error_line(exc: Exception) -> str:
    detail = str(exc).splitlines()[0].strip() if str(exc).strip() else exc.__class__.__name__
    if len(detail) > 140:
        return detail[:139] + "…"
    return detail


def scrub(detail: str, secret: str) -> str:
    if secret and secret in detail:
        return detail.replace(secret, "***")
    return detail


def deepl_source(code: str) -> str | None:
    code = code.strip().lower()
    if code in {"", "auto"}:
        return None
    return code.split("-", 1)[0].upper()


def deepl_target(code: str) -> str:
    # DeepL does not accept EN or PT as target codes.
    aliases = {
        "en": "EN-US",
        "pt": "PT-BR",
        "zh": "ZH-HANS",
    }
    code = code.strip().lower()
    if code in aliases:
        return aliases[code]
    return code.upper()


def load_google_translator():
    try:
        from deep_translator import GoogleTranslator
    except ImportError as exc:
        raise RuntimeError(
            "Falta deep-translator para usar Google.\n"
            "    python3 -m pip install deep-translator==1.11.4"
        ) from exc
    return GoogleTranslator


def load_deepl():
    try:
        import deepl
    except ImportError as exc:
        raise RuntimeError(
            "Falta el paquete deepl.\n"
            "    python3 -m pip install deepl"
        ) from exc
    return deepl


def deepl_client_class(deepl_module):
    """DeepL 2 renamed Translator to DeepLClient. Keep both names."""
    client_class = getattr(deepl_module, "DeepLClient", None)
    if client_class is None:
        client_class = getattr(deepl_module, "Translator", None)
    if client_class is None:
        raise RuntimeError(
            "El paquete deepl instalado no tiene DeepLClient ni Translator.\n"
            "    python3 -m pip install -U deepl"
        )
    return client_class


def build_engine(kind: str, source: str, target: str, deepl_key: str = "") -> dict:
    if kind == "none":
        return {"kind": "none", "client": None, "secret": ""}
    if kind == "google":
        google_translator = load_google_translator()
        try:
            client = google_translator(source=source, target=target)
        except Exception as exc:
            raise RuntimeError(
                f"No pude preparar Google Translate ({source} → {target}): {exc}"
            ) from exc
        return {"kind": "google", "client": client, "secret": ""}

    if not deepl_key:
        raise RuntimeError("Falta la clave de DeepL.")
    deepl = load_deepl()
    try:
        client = deepl_client_class(deepl)(deepl_key)
    except Exception as exc:
        raise RuntimeError(scrub(f"No pude preparar DeepL: {exc}", deepl_key)) from exc
    return {"kind": "deepl", "client": client, "secret": deepl_key}


def deepl_translations(
    engine: dict,
    texts: list[str],
    source: str,
    target: str,
) -> tuple[list[str], str | None]:
    results = [""] * len(texts)
    pending = [(index, text) for index, text in enumerate(texts) if text]
    if not pending:
        return results, None
    try:
        translated = engine["client"].translate_text(
            [text for _, text in pending],
            source_lang=deepl_source(source),
            target_lang=deepl_target(target),
        )
    except Exception as exc:
        return results, scrub(error_line(exc), engine["secret"])
    if not isinstance(translated, list):
        translated = [translated]
    if len(translated) != len(pending):
        return results, "DeepL devolvió un número de líneas distinto al enviado."
    for (index, _), item in zip(pending, translated):
        results[index] = getattr(item, "text", "") or ""
    return results, None


def translate_line(engine: dict, text: str) -> tuple[str, str | None]:
    if engine["kind"] == "none" or not text:
        return "", None
    if engine["kind"] != "google":
        return "", None
    try:
        return engine["client"].translate(text) or "", None
    except Exception as exc:
        return "", scrub(error_line(exc), engine["secret"])
