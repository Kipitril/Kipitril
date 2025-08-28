from flask import Flask, request, jsonify


app = Flask(__name__)


# In-memory store for Run B
items = []
next_id = 1


@app.get("/items")
def list_items():
	return jsonify(items)


@app.post("/items")
def create_item():
	global next_id
	data = request.get_json(silent=True) or {}
	name = data.get("name")
	if not isinstance(name, str) or not name:
		return jsonify({"error": "name is required"}), 400

	item = {"id": next_id, "name": name}
	items.append(item)
	next_id += 1
	return jsonify(item), 201


if __name__ == "__main__":
	app.run(host="0.0.0.0", port=5002)

