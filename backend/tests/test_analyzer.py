from app.analyzer import analyze_project


def test_dependencies_cycles_and_impact():
    result = analyze_project([
        ("demo/main.py", b"from service import run\n"),
        ("demo/service.py", b"from database import connect\ndef run(): pass\n"),
        ("demo/database.py", b"from service import run\ndef connect(): pass\n"),
        ("demo/utils/file.py", b"def read(): pass\n"),
    ])
    assert result.summary.files == 4
    assert result.summary.cycles == 1
    database = next(node for node in result.nodes if node.id == "database.py")
    assert database.dependents == ["service.py"]
    assert "main.py" in database.impact


def test_function_call_graph():
    result = analyze_project([
        ("demo/main.py", b"""
from service import Service
def greet():
    s = Service()
    s.run()
greet()
"""),
        ("demo/service.py", b"""
from database import connect
class Service:
    def run(self):
        self.helper()
        connect()
    def helper(self):
        pass
"""),
        ("demo/database.py", b"""
def connect():
    pass
"""),
    ])
    funcs = {f.id: f for f in result.functions}
    assert "main.py::greet" in funcs
    assert "service.py::Service.run" in funcs
    assert "service.py::Service.helper" in funcs
    assert "database.py::connect" in funcs

    edges = {(e.source, e.target) for e in result.function_edges}
    assert ("main.py::greet", "service.py::Service.run") in edges
    assert ("service.py::Service.run", "service.py::Service.helper") in edges
    assert ("service.py::Service.run", "database.py::connect") in edges


def test_class_inheritance():
    result = analyze_project([
        ("demo/service.py", b"""
class BaseService:
    def run(self):
        pass
"""),
        ("demo/custom_service.py", b"""
from service import BaseService
class CustomService(BaseService):
    def run(self):
        super().run()
"""),
    ])
    classes = {c.id: c for c in result.classes}
    assert "service.py::BaseService" in classes
    assert "custom_service.py::CustomService" in classes

    custom = classes["custom_service.py::CustomService"]
    assert custom.bases == ["service.py::BaseService"]

    inheritance = {(e.source, e.target) for e in result.inheritance_edges}
    assert ("custom_service.py::CustomService", "service.py::BaseService") in inheritance



