import os
import faiss
import pickle

DB_PATH = r'c:\Users\SSAFY\Desktop\PJT\PJT\DB'
FAISS_INDEX_PATH = os.path.join(DB_PATH, 'index.faiss')
METADATA_PATH = os.path.join(DB_PATH, 'index.pkl')

def inspect():
    print(f"Checking DB at: {DB_PATH}")
    if not os.path.exists(FAISS_INDEX_PATH):
        print("❌ FAISS file missing")
        return
    if not os.path.exists(METADATA_PATH):
        print("❌ Metadata file missing")
        return

    try:
        index = faiss.read_index(FAISS_INDEX_PATH)
        print(f"✅ FAISS Index: {index.ntotal} vectors, dimension {index.d}")
    except Exception as e:
        print(f"❌ FAISS Load Error: {e}")

    try:
        with open(METADATA_PATH, 'rb') as f:
            data = pickle.load(f)
            print(f"✅ Metadata type: {type(data)}")
            if isinstance(data, list):
                print(f"✅ Metadata length: {len(data)}")
                if len(data) > 0:
                    print(f"✅ First entry type: {type(data[0])}")
            elif isinstance(data, tuple):
                print(f"✅ Metadata tuple length: {len(data)}")
            elif hasattr(data, 'docstore'):
                print(f"✅ Langchain FAISS object detected")
    except Exception as e:
        print(f"❌ Metadata Load Error: {e}")

if __name__ == "__main__":
    inspect()
