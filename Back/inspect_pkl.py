import pickle
import os

# 경로 설정
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
METADATA_PATH = os.path.join(BASE_DIR, '..', 'DB', 'index.pkl')

print(f"Checking file: {METADATA_PATH}")

try:
    with open(METADATA_PATH, 'rb') as f:
        data = pickle.load(f)
        print(f"Data type: {type(data)}")
        
        if isinstance(data, tuple):
            print(f"Tuple length: {len(data)}")
            for i, item in enumerate(data):
                print(f"Item {i} type: {type(item)}")
                print(f"Item {i} preview: {str(item)[:100]}")
        elif isinstance(data, list):
            print(f"List length: {len(data)}")
            if len(data) > 0:
                print(f"First item type: {type(data[0])}")
                print(f"First item preview: {str(data[0])[:100]}")
        else:
            print(f"Data preview: {str(data)[:200]}")
            
except Exception as e:
    print(f"Error: {e}")
