const c = db.getSiblingDB('lab_climb').getCollection('demo_' + new ObjectId().toHexString())
try {
  printjson(c.insertMany([{'name': 'Ребро', 'grade': 5}, {'name': 'Стена', 'grade': 6}, {'name': 'Арка', 'grade': 6}]))
  printjson(c.find({grade: 6}).toArray())
  printjson(c.updateOne({name: 'Ребро'}, {$set: {name: 'Гребень'}}))
  printjson(c.deleteMany({grade: 6}))
  printjson(c.find().toArray())
} finally { c.drop() }
