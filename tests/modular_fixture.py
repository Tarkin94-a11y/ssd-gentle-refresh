"""Adapt legacy patch.object calls to the individual modules under test."""
from importlib import import_module
from types import ModuleType

from tools.assemble import UNITS


class Fixture(ModuleType):
    def __init__(self):
        super().__init__('modular_review')
        # Load the production entry point before enumerating its dependencies.
        import_module('app.main')
        self._owners = {}
        for unit in UNITS:
            module = import_module('app.' + unit.replace('/', '.'))
            for name, value in vars(module).items():
                if name.startswith('__'):
                    continue
                if name in vars(self) and vars(self)[name] is not value:
                    raise ValueError(f'Ambiguous test patch target {name} in {unit}')
                vars(self)[name] = value
                self._owners.setdefault(name, []).append(module)

    def __setattr__(self, name, value):
        super().__setattr__(name, value)
        for module in vars(self).get('_owners', {}).get(name, ()):
            setattr(module, name, value)


application = Fixture()
