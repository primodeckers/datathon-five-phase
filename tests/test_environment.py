def test_imports(monkeypatch):
    monkeypatch.setenv("DO_NOT_TRACK", "1")
    import evidently
    import fastapi
    import mlflow
    import sklearn
    import uvicorn

    for package in (evidently, fastapi, mlflow, sklearn, uvicorn):
        assert package.__version__
