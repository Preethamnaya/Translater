from flask import Flask, request, jsonify, render_template
from deep_translator import GoogleTranslator
from deep_translator.constants import GOOGLE_LANGUAGES_TO_CODES

app = Flask(__name__)

# Build a sorted language list for the dropdown
# deep_translator provides a dict: {language_name: code}
LANGUAGES = {code: name for name, code in GOOGLE_LANGUAGES_TO_CODES.items()}

LANGUAGE_LIST = sorted(
    [{"code": code, "name": name.title()} for name, code in GOOGLE_LANGUAGES_TO_CODES.items()],
    key=lambda x: x["name"]
)

@app.route("/")
def index():
    return render_template("index.html", languages=LANGUAGE_LIST)

@app.route("/translate", methods=["POST"])
def translate():
    data = request.get_json()
    text = data.get("text", "").strip()
    src_lang = data.get("src_lang", "auto")
    dest_lang = data.get("dest_lang", "kn")  # Default: Kannada

    if not text:
        return jsonify({"error": "No text provided"}), 400

    try:
        # deep_translator uses "auto" for auto-detect
        translator = GoogleTranslator(source=src_lang, target=dest_lang)
        translated = translator.translate(text)

        # Detect the source language if auto
        detected = src_lang
        detected_name = LANGUAGES.get(detected, detected).title()
        if src_lang == "auto":
            detect_translator = GoogleTranslator(source="auto", target="en")
            detected = detect_translator.detect(text) if hasattr(detect_translator, "detect") else "auto"
            # Fallback: just label it "Auto Detected"
            detected_name = LANGUAGES.get(detected, "Auto Detected").title()

        return jsonify({
            "translated_text": translated,
            "detected_lang": detected,
            "detected_lang_name": detected_name,
            "pronunciation": ""
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/detect", methods=["POST"])
def detect():
    data = request.get_json()
    text = data.get("text", "").strip()
    if not text:
        return jsonify({"lang": "auto", "lang_name": "Auto Detect"})
    try:
        translator = GoogleTranslator(source="auto", target="en")
        # deep_translator doesn't directly expose detect, so translate a tiny snippet
        # and get the source language from the translator object after translation
        lang_code = translator.source  # "auto" unless resolved
        # Use langdetect as a lightweight fallback
        try:
            from langdetect import detect as langdetect_detect
            lang_code = langdetect_detect(text)
        except Exception:
            lang_code = "auto"

        lang_name = LANGUAGES.get(lang_code, lang_code).title()
        return jsonify({"lang": lang_code, "lang_name": lang_name, "confidence": None})
    except Exception as e:
        return jsonify({"lang": "auto", "lang_name": "Auto Detect"})

if __name__ == "__main__":
    app.run(debug=True)
