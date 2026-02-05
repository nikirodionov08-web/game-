class Registry:

    def __init__(self):
        self.views = {}

    def register_view(self, name, view_class):
        self.views[name] = view_class

    def get_view(self, name):
        return self.views.get(name)

registry = Registry()
