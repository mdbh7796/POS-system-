class I18NManager:
    """
    Manages Internationalization and language settings.
    """
    def __init__(self):
        self.current_language = "en"
        self.languages = ["en", "fr", "ar", "es"]

    def get_available_languages(self):
        """Return a list of available language codes."""
        return self.languages

    def set_language(self, lang_code):
        """Set the current language."""
        if lang_code in self.languages:
            self.current_language = lang_code
            return True
        return False
