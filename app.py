"""Ponto de entrada. Rode com:  python app.py"""
import os

from asck import criar_app

app = criar_app()

if __name__ == "__main__":
    porta = int(os.environ.get("PORT", 5000))
    # Debug só é ligado explicitamente (nunca use em produção).
    app.run(host="127.0.0.1", port=porta, debug=os.environ.get("ASCK_DEBUG") == "1")
