import pickle
import os
import sys

# Mock langchain modules to avoid import errors during unpickling
class MockModule:
    def __getattr__(self, name):
        return MockModule()

sys.modules['langchain_community'] = MockModule()
sys.modules['langchain_community.vectorstores'] = MockModule()
sys.modules['langchain_community.vectorstores.faiss'] = MockModule()
sys.modules['langchain.schema'] = MockModule()
sys.modules['langchain.schema.document'] = MockModule()

# Path setup
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
METADATA_PATH = os.path.join(BASE_DIR, '..', 'DB', 'index.pkl')
OUTPUT_PATH = os.path.join(BASE_DIR, 'rag_inspection.txt')

def inspect_data(data, file):
    file.write(f"Data Type: {type(data)}\n")
    
    if isinstance(data, tuple):
        file.write(f"Tuple Length: {len(data)}\n")
        for i, item in enumerate(data):
            file.write(f"\n--- Tuple Item {i} ---\n")
            inspect_data(item, file)
    elif isinstance(data, dict):
        file.write(f"Dict Keys: {list(data.keys())[:10]}\n")
        if len(data) > 0:
            first_val = next(iter(data.values()))
            file.write(f"First Value Type: {type(first_val)}\n")
            file.write(f"First Value Preview: {str(first_val)[:200]}\n")
    elif hasattr(data, '__dict__'):
        file.write(f"Object Attributes: {list(data.__dict__.keys())}\n")
        if hasattr(data, '_dict'):
             file.write(f"Has _dict attribute. Keys: {list(data._dict.keys())[:5]}\n")
             if len(data._dict) > 0:
                 first_val = next(iter(data._dict.values()))
                 file.write(f"First _dict Value Type: {type(first_val)}\n")
                 file.write(f"First _dict Value Preview: {str(first_val)[:200]}\n")
    else:
        file.write(f"Value Preview: {str(data)[:200]}\n")

try:
    with open(OUTPUT_PATH, 'w', encoding='utf-8') as out_file:
        out_file.write(f"Inspecting {METADATA_PATH}\n\n")
        
        if not os.path.exists(METADATA_PATH):
            out_file.write("File not found!\n")
        else:
            with open(METADATA_PATH, 'rb') as f:
                data = pickle.load(f)
                inspect_data(data, out_file)
                
    print("Inspection complete. Check rag_inspection.txt")
except Exception as e:
    print(f"Error: {e}")
