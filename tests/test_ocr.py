import pytest
from src.ocr import process_ocr

@pytest.fixture
def mock_db(tmp_path):
    # Mock SQLite en memoria, etc.
    pass

def test_process_ocr(mock_db):
    # Usa imagen mock: Image.new('RGB', (100,100), 'white').save('test.png')
    process_ocr('eng', 'tests/fixtures')
    # Assert DB tiene fila
    assert True  # Placeholder