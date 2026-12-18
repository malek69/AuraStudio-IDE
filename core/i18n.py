STRINGS = {
    "pl": {
        "proj": "Projekt:", "view": "Widok:",
        "tabs": ["Testy Emu", "Sceny", "Warsztat", "GitHub", "Prompty", "Config"],
        "chat_btns": ["Wklej do Konsoli", "Wklej wynik do Czatu", "Zastosuj z Czatu", "Cofnij (Git)"],
        "proj_btns": ["Uruchom App Amiga", "Uruchom Build", "THEA1200 USB", "Import .sh"],
        "docks": ["Kamienie Milowe", "Narzędzia", "Konsola"],
    },
    "en": {
        "proj": "Project:", "view": "Layout:",
        "tabs": ["Emu Tests", "Scenes", "Workbench", "GitHub", "Prompts", "Config"],
        "chat_btns": ["Paste to Console", "Output to Chat", "Apply from Chat", "Undo (Git)"],
        "proj_btns": ["Run Amiga App", "Run Build", "THEA1200 USB", "Import .sh"],
        "docks": ["Milestones", "Tools", "Console"],
    },
}

def tr(cfg, key):
    lang = (cfg.data.get("lang", "pl") if cfg else "pl").lower()
    return STRINGS.get(lang, STRINGS["pl"]).get(key, STRINGS["pl"][key])
