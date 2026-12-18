import os
from uuid import uuid4
from pymongo import MongoClient

def insert_document(collection, data):
    return collection.insert_one(data).inserted_id

def find_document(collection, query, many=False):
    return list(collection.find(query)) if many else collection.find_one(query)

def update_document(collection, query, changes):
    return collection.update_one(query, {"$set": changes}).modified_count

def delete_document(collection, query):
    return collection.delete_one(query).deleted_count

def demo(c):
    records = [{"name": n, "grade": k} for n,k in [('Ребро', 5), ('Стена', 6), ('Арка', 6)]]
    c.insert_many(records)
    print("insert_many", list(c.find({}, {"_id": 0})))
    matches = find_document(c, {"grade": 6}, many=True)
    print("find", [x["name"] for x in matches])
    assert len(matches) == 2
    key = insert_document(c, {"name":"Эскиз", "grade":5})
    q = {"_id":key}
    print("insert_one",find_document(c,q))
    assert update_document(c,q,{"name":"Гребень"}) == 1
    print("update_one",find_document(c,q))
    assert find_document(c,q)["name"] == "Гребень"
    assert delete_document(c,q) == 1
    print("delete_one, find_one",find_document(c,q))
    assert find_document(c,q) is None
    deleted = c.delete_many({"grade": 6}).deleted_count
    print("delete_many",deleted,"осталось",c.count_documents({}))
    assert deleted==2 and c.count_documents({})==1

if __name__=="__main__":
    with MongoClient(os.getenv("MONGODB_URI","mongodb://127.0.0.1:27017"),serverSelectionTimeoutMS=5000) as cli:
        print("MongoDB",cli.server_info()["version"],"ping",cli.admin.command("ping")["ok"])
        coll = cli["lab_climb"]["routes_"+uuid4().hex]
        try:
            demo(coll)
        finally:
            coll.drop()  # только новая коллекция этого запуска
