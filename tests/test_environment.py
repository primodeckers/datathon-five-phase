def test_imports():
    import fastapi
    import mlflow
    import sklearn
    import uvicorn

    for package in (fastapi, mlflow, sklearn, uvicorn):
        assert package.__version__
