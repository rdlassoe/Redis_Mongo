from flask import Flask, jsonify
from pymongo import MongoClient
import redis
app = Flask(__name__)

mongo_client = MongoClient("mongodb://localhost:27017/")
db_mongo = mongo_client["municipios"]
muni_col = db_mongo["pueblo"]

cache = redis.Redis(host="localhost",port=6379,db=3, decode_responses=True)

@app.route("/municipio/<nombre>")
def obtener_municipio(nombre):
            if (municipio_cache := cache.get(nombre)):
                    return jsonify({"origen": "redis", "datos": eval(municipio_cache)})
            else:
                    municipio = muni_col.find_one({"nombre": nombre}, {"_id": 0})
            if municipio:
                    cache.set(nombre, str(municipio), ex=100) 
                    return jsonify({"origen": "mongo", "datos": municipio})
            else:
                    return jsonify({"error": "municipio no encontrado"}), 404


if __name__ == "__main__":
            app.run(debug=True)

