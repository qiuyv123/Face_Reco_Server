import faiss
import numpy as np
import json
from sqlalchemy.orm import Session
import app.database.models as models
import app.database.schemas as schemas
class FaceVectorIndex:
    def __init__(self, dimension=512):
        # 创建索引（余弦相似度）
        self.index = faiss.IndexFlatIP(dimension)  # 内积相似度
        self.id_map = {}  # 映射索引ID到数据库ID
        
    def add_vectors(self, vectors, db_ids):
        """添加向量到索引"""
        # 归一化（用于余弦相似度）
        faiss.normalize_L2(vectors)
        start_id = self.index.ntotal
        self.index.add(vectors.astype('float32'))
        for i, db_id in enumerate(db_ids):
            self.id_map[start_id + i] = db_id
            
    def search(self, query_vector, top_k=5):
        """搜索最相似的向量"""
        query_vector = np.array([query_vector], dtype='float32')
        faiss.normalize_L2(query_vector)
        
        distances, indices = self.index.search(query_vector, top_k)
        
        # 转换回数据库ID
        results = []
        for dist, idx in zip(distances[0], indices[0]):
            if idx != -1:
                results.append({
                    "db_id": self.id_map.get(int(idx)),
                    "similarity": float(dist)
                })
        return results

def load_all_vectors_to_index(db: Session):

    users = db.query(models.User).all()
    if not users:
        return None

    vector_list = []
    id_list = []

    for user in users:
  
        if isinstance(user.face_vector, str):
            vec = json.loads(user.face_vector)
        else:
            vec = user.face_vector
        
        vector_list.append(vec)
        id_list.append(user.user_id)


    all_vectors = np.array(vector_list).astype('float32')
    
    face_index = FaceVectorIndex(dimension=512)
    face_index.add_vectors(all_vectors, id_list)
    
    return face_index

