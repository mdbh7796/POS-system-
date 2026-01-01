class KeyboardShortcuts:
    """
    Manages global keyboard shortcuts.
    """
    def __init__(self, app):
        self.app = app
        self.bind_shortcuts()

    def bind_shortcuts(self):
        """Bind keyboard events to actions."""
        # self.app.bind('<Control-s>', lambda e: self.app.quick_sale())
        pass
