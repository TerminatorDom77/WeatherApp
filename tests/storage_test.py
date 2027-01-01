from model.services import StorageManager
import pytest
from pyspark.testing import assertDataFrameEqual

@pytest.fixture
def storager():
    return StorageManager()

@pytest.fixture
def test_data(spark):
    data = [(1,4), (2,5), (3,6)]
    return spark.createDataFrame(data=data, schema="col1 int, col2 int")

def test_store_data1(storager, test_data):
    storager.store_data(test_data)
    assertDataFrameEqual(test_data, storager.data)