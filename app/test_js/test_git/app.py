from flask import Flask, render_template, request, jsonify
from manager_stm32_copy import Manager_STM32
import logging

# Tắt log request
logging.getLogger('werkzeug').setLevel(logging.ERROR)

app = Flask(__name__)
stm32 = Manager_STM32()
stm32.init()

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/status")
def api_status():
    return jsonify(stm32.get_all_states())


@app.route("/api/toggle", methods=["POST"])
def api_toggle():
    data = request.json
    name = data["name"]
    value = data["value"]
    stm32.set_state(name, value)
    print("---------------------------------Start-----------------------------")
    stm32.print_active_status()
    print("--------------------------------------------------------------")
    return jsonify({"ok": True})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False,use_reloader=False)
