from flask import Flask, render_template, request
from web3 import Web3

# ============================================================
# FLASK APP
# ============================================================

app = Flask(__name__)

# ============================================================
# GANACHE CONNECTION
# ============================================================

GANACHE_URL = "http://127.0.0.1:7545"

web3 = Web3(Web3.HTTPProvider(GANACHE_URL))

# ============================================================
# HOME ROUTE
# ============================================================

@app.route("/", methods=["GET", "POST"])
def index():

    message = ""
    tx_hash = ""

    if request.method == "POST":

        # ----------------------------------------------------
        # GET FORM DATA
        # ----------------------------------------------------

        sender_address = request.form["sender_address"]

        receiver_address = request.form["receiver_address"]

        private_key = request.form["private_key"]

        user_message = request.form["message"]

        # ----------------------------------------------------
        # CHECK CONNECTION
        # ----------------------------------------------------

        if not web3.is_connected():

            message = "❌ Failed to connect to Ganache"

            return render_template(
                "index.html",
                message=message
            )

        try:

            # ------------------------------------------------
            # CONVERT MESSAGE TO HEX
            # ------------------------------------------------

            hex_message = web3.to_hex(
                text=user_message
            )

            # ------------------------------------------------
            # GET NONCE
            # ------------------------------------------------

            nonce = web3.eth.get_transaction_count(
                sender_address
            )

            # ------------------------------------------------
            # GAS SETTINGS
            # ------------------------------------------------

            gas_limit = 100000

            gas_price = web3.eth.gas_price

            # ------------------------------------------------
            # CREATE TRANSACTION
            # ------------------------------------------------

            transaction = {
                "nonce": nonce,
                "to": receiver_address,
                "value": 0,
                "gas": gas_limit,
                "gasPrice": gas_price,
                "data": hex_message,
                "chainId": 1337
            }

            # ------------------------------------------------
            # SIGN TRANSACTION
            # ------------------------------------------------

            signed_transaction = (
                web3.eth.account.sign_transaction(
                    transaction,
                    private_key
                )
            )

            # ------------------------------------------------
            # SEND TRANSACTION
            # ------------------------------------------------

            transaction_hash = (
                web3.eth.send_raw_transaction(
                    signed_transaction.raw_transaction
                )
            )

            tx_hash = web3.to_hex(
                transaction_hash
            )

            # ------------------------------------------------
            # WAIT FOR RECEIPT
            # ------------------------------------------------

            receipt = (
                web3.eth.wait_for_transaction_receipt(
                    transaction_hash
                )
            )

            # ------------------------------------------------
            # SUCCESS MESSAGE
            # ------------------------------------------------

            message = (
                f"✅ Message Sent Successfully "
                f"| Block: {receipt.blockNumber}"
            )

        except Exception as e:

            message = f"❌ Error: {str(e)}"

    return render_template(
        "index.html",
        message=message,
        tx_hash=tx_hash
    )

# ============================================================
# RUN APP
# ============================================================

if __name__ == "__main__":

    app.run(debug=True)